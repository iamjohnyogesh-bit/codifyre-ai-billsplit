"""Command line interface: python -m billsplit <expenses.csv> [--out DIR]"""
import argparse
import os

from .model import Group
from .report import balances_csv, load_csv, report, settlements_csv
from .dashboard import render_dashboard


def main(argv=None):
    ap = argparse.ArgumentParser(prog="billsplit",
                                 description="Split group expenses and settle up with minimal transfers.")
    ap.add_argument("csv", help="expenses CSV (see README for columns)")
    ap.add_argument("--name", default=None, help="group name (default: derived from filename)")
    ap.add_argument("--out", default="out", help="output directory (default: out)")
    args = ap.parse_args(argv)

    expenses = load_csv(args.csv)
    members = []
    for e in expenses:
        for p in [e.paid_by] + e.participants:
            if p not in members:
                members.append(p)
    group = Group(name=args.name or os.path.splitext(os.path.basename(args.csv))[0],
                  members=members, expenses=expenses)
    rep = report(group)

    os.makedirs(args.out, exist_ok=True)
    dash_path = os.path.join(args.out, "dashboard.html")
    bal_path = os.path.join(args.out, "balances.csv")
    set_path = os.path.join(args.out, "settlements.csv")
    with open(dash_path, "w", encoding="utf-8") as fh:
        fh.write(render_dashboard(rep))
    with open(bal_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(balances_csv(group, rep["balances"]))
    with open(set_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(settlements_csv(rep["plan"]))

    print(rep["text"])
    print(f"\nWrote: {dash_path}, {bal_path}, {set_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
