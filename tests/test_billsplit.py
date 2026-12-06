import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from billsplit.model import Expense, Group
from billsplit.report import balances_csv, load_csv, report, settlements_csv
from billsplit.split import balances, owe_cents, settlements

A, B, C = "Asha", "Bala", "Chitra"


def exp(paid_by, cents, parts, mode="equal", shares=None):
    return Expense(paid_by=paid_by, amount_cents=cents, description="t",
                   participants=list(parts), mode=mode, shares=shares or {})


class EqualSplitTest(unittest.TestCase):
    def test_even(self):
        self.assertEqual(owe_cents(exp(A, 900, [A, B, C])), {A: 300, B: 300, C: 300})

    def test_odd_cent_goes_to_first(self):
        r = owe_cents(exp(A, 100, [A, B, C]))
        self.assertEqual(sum(r.values()), 100)
        self.assertEqual(r[A], 34)

    def test_uneven_five_way(self):
        r = owe_cents(exp(A, 9999, [A, B, C, "D", "E"]))
        self.assertEqual(sum(r.values()), 9999)


class OtherSplitModesTest(unittest.TestCase):
    def test_exact(self):
        e = exp(A, 1000, [A, B], mode="exact", shares={A: 400, B: 600})
        self.assertEqual(owe_cents(e), {A: 400, B: 600})

    def test_shares_weights(self):
        e = exp(A, 900, [A, B, C], mode="shares", shares={A: 2, B: 1, C: 1})
        self.assertEqual(owe_cents(e), {A: 450, B: 225, C: 225})

    def test_percent(self):
        e = exp(A, 8000, [A, B], mode="percent", shares={A: 75, B: 25})
        self.assertEqual(owe_cents(e), {A: 6000, B: 2000})

    def test_exact_must_add_up(self):
        with self.assertRaises(ValueError):
            exp(A, 1000, [A, B], mode="exact", shares={A: 400, B: 500}).validate()

    def test_percent_must_total_100(self):
        with self.assertRaises(ValueError):
            exp(A, 1000, [A, B], mode="percent", shares={A: 50, B: 40}).validate()


class BalanceTest(unittest.TestCase):
    def test_single_payer(self):
        g = Group("t", [A, B, C], [exp(A, 900, [A, B, C])])
        self.assertEqual(balances(g), {A: 600, B: -300, C: -300})

    def test_balances_sum_to_zero(self):
        g = Group("t", [A, B, C], [exp(A, 900, [A, B, C]), exp(B, 501, [A, C])])
        self.assertEqual(sum(balances(g).values()), 0)

    def test_unknown_member_rejected(self):
        g = Group("t", [A, B])
        with self.assertRaises(ValueError):
            g.add(exp("Nobody", 100, [A]))


class SettlementTest(unittest.TestCase):
    def test_simple_chain(self):
        plan = settlements({A: 600, B: -300, C: -300})
        self.assertEqual(sorted(plan), [(B, A, 300), (C, A, 300)])

    def test_at_most_n_minus_1_transfers(self):
        bal = {A: 100, B: 100, C: -50, "D": -150}
        plan = settlements(bal)
        self.assertLessEqual(len(plan), 3)
        net = {A: 0, B: 0, C: 0, "D": 0}
        for d, c, v in plan:
            net[d] += v
            net[c] -= v
        # transfers must exactly cancel every balance
        self.assertEqual(net, {k: -v for k, v in bal.items()})

    def test_already_settled(self):
        self.assertEqual(settlements({A: 0, B: 0}), [])

    def test_full_circle_resolves(self):
        # A paid for B, B paid for C, C paid for A -> everyone settled
        g = Group("t", [A, B, C], [exp(A, 300, [B]), exp(B, 300, [C]), exp(C, 300, [A])])
        self.assertEqual(settlements(balances(g)), [])


class CsvAndCliTest(unittest.TestCase):
    def test_roundtrip_sample(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "sample_data", "expenses.csv")
        expenses = load_csv(path)
        self.assertEqual(len(expenses), 14)
        self.assertEqual(sum(e.amount_cents for e in expenses), 350185)

    def test_cli_end_to_end(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, "-m", "billsplit",
                                os.path.join(root, "sample_data", "expenses.csv"),
                                "--out", tmp], cwd=root, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            for name in ("dashboard.html", "balances.csv", "settlements.csv"):
                self.assertTrue(os.path.getsize(os.path.join(tmp, name)) > 50)
            self.assertIn("Settle up:", r.stdout)
            html_out = open(os.path.join(tmp, "dashboard.html"), encoding="utf-8").read()
            self.assertIn("Codifyre AI", html_out)
            self.assertIn("theme-toggle", html_out)

    def test_csv_exports_parse(self):
        g = Group("t", [A, B], [exp(A, 1000, [A, B])])
        rep = report(g)
        self.assertIn("Asha,5.00", balances_csv(g, rep["balances"]))
        self.assertIn("Bala,Asha,5.00", settlements_csv(rep["plan"]))


if __name__ == "__main__":
    unittest.main()
