"""CSV loading and text/CSV reporting."""
import csv
import io

from .model import Expense
from .split import balances, settlements


def money(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}${abs(cents) // 100}.{abs(cents) % 100:02d}"


def load_csv(path):
    """Load expenses from CSV.

    Columns: paid_by, amount, description, participants, mode, shares,
    category, date. `participants` is `;`-separated. `shares` is
    `name:value;...` and its values follow the split mode (weights,
    cents, or percent). Blank mode/shares default to an equal split.
    """
    expenses = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            shares = {}
            for pair in (row.get("shares") or "").split(";"):
                pair = pair.strip()
                if not pair:
                    continue
                name, _, val = pair.partition(":")
                shares[name.strip()] = val.strip()
            mode = (row.get("mode") or "equal").strip() or "equal"
            if mode == "percent":
                shares = {k: float(v) for k, v in shares.items()}
            elif mode in ("shares", "exact"):
                shares = {k: int(round(float(v))) for k, v in shares.items()}
            expenses.append(Expense(
                paid_by=row["paid_by"].strip(),
                amount_cents=int(round(float(row["amount"]) * 100)),
                description=(row.get("description") or "").strip(),
                participants=[p.strip() for p in row["participants"].split(";") if p.strip()],
                mode=mode,
                shares=shares,
                category=(row.get("category") or "general").strip(),
                date=(row.get("date") or "").strip(),
            ))
    return expenses


def summary_text(group, bal, plan):
    lines = [f"Group: {group.name}", f"Members: {', '.join(group.members)}",
             f"Expenses: {len(group.expenses)}  Total: {money(group.total_cents())}", "",
             "Balances:"]
    for m in group.members:
        b = bal[m]
        tag = "is owed" if b > 0 else ("owes" if b < 0 else "settled")
        lines.append(f"  {m:<12} {money(abs(b)):>10} {tag}")
    lines.append("")
    if plan:
        lines.append("Settle up:")
        for d, c, cents in plan:
            lines.append(f"  {d} -> {c}: {money(cents)}")
    else:
        lines.append("Everyone is already settled.")
    return "\n".join(lines)


def by_category(group):
    cats = {}
    for e in group.expenses:
        cats[e.category] = cats.get(e.category, 0) + e.amount_cents
    return dict(sorted(cats.items(), key=lambda kv: -kv[1]))


def settlements_csv(plan):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["from", "to", "amount"])
    for d, c, cents in plan:
        w.writerow([d, c, f"{cents / 100:.2f}"])
    return buf.getvalue()


def balances_csv(group, bal):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["member", "balance"])
    for m in group.members:
        w.writerow([m, f"{bal[m] / 100:.2f}"])
    return buf.getvalue()


def report(group):
    bal = balances(group)
    plan = settlements(bal)
    return {"group": group, "balances": bal, "plan": plan,
            "by_category": by_category(group),
            "text": summary_text(group, bal, plan)}
