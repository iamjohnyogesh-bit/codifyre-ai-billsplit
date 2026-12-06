# Codifyre AI - BillSplit

Split group expenses and settle up with the fewest possible transfers. Trips, roommate rent, team lunches: one CSV in, and BillSplit tells everyone exactly who pays whom.

Built by **Codifyre AI** - small, dependency-free tools that do one job well.

## What it does

- Reads a plain CSV of shared expenses (who paid, how much, split between whom).
- Four split modes: **equal**, **shares** (weights, e.g. Karan had two rides), **percent**, and **exact** amounts.
- Computes each person's net balance with integer-cent math (no float drift; rounding remainder is absorbed so totals always match).
- Produces a **minimal greedy settlement plan**: at most `n-1` transfers for `n` people with a balance.
- Exports `balances.csv`, `settlements.csv` and a **dark/light dashboard** (`dashboard.html`).

## Quickstart

```bash
git clone https://github.com/iamjohnyogesh-bit/codifyre-ai-billsplit.git
cd codifyre-ai-billsplit
python gen_sample.py            # writes sample_data/expenses.csv (Goa trip, 5 friends, 14 expenses)
python -m billsplit sample_data/expenses.csv
```

Sample output:

```
Group: expenses
Members: Yogesh, Arun, Divya, Karan, Meera
Expenses: 14  Total: $3,501.85

Balances:
  Yogesh           $46.41 is owed
  Arun            $718.00 is owed
  Divya           $211.18 owes
  Karan           $447.00 owes
  Meera           $106.23 owes

Settle up:
  Karan -> Arun: $447.00
  Divya -> Arun: $211.18
  Meera -> Arun: $59.82
  Meera -> Yogesh: $46.41

Wrote: out/dashboard.html, out/balances.csv, out/settlements.csv
```

Four transfers instead of a tangle of IOUs, and the trip is settled.

## CSV format

| column | meaning |
|---|---|
| `date` | free text, e.g. `2026-01-03` |
| `paid_by` | who fronted the money |
| `amount` | total in decimal, e.g. `95.00` |
| `description` | free text |
| `category` | free text, used by the dashboard |
| `participants` | `;`-separated names sharing the cost |
| `mode` | `equal` (default), `shares`, `exact`, or `percent` |
| `shares` | `Name:value;...` - weights, cents, or percent depending on mode |

## Your own data

Point it at any CSV with those columns:

```bash
python -m billsplit my_expenses.csv --name "Flat 4B March" --out out
```

## Run the tests

```bash
python -m unittest discover -s tests -v   # 16 tests
```

## Privacy

Everything runs locally in the Python standard library. No accounts, no network, no uploads.

## License

MIT - see [LICENSE](LICENSE).
