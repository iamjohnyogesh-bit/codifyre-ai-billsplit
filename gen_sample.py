"""Generate a realistic sample: a 4-day friends' trip to Goa."""
import csv
import random

random.seed(13)

PEOPLE = ["Arun", "Divya", "Karan", "Meera", "Yogesh"]

ROWS = [
    # date, paid_by, amount, description, category, participants, mode, shares
    ("2026-01-02", "Yogesh", 480.00, "Train tickets Madurai-Goa", "travel", "all", "equal", ""),
    ("2026-01-02", "Divya", 60.50, "Station snacks", "food", "all", "equal", ""),
    ("2026-01-03", "Arun", 340.00, "Beach shack lunch", "food", "all", "equal", ""),
    ("2026-01-03", "Meera", 520.00, "Two hotel rooms night 1", "stay", "all", "equal", ""),
    ("2026-01-03", "Karan", 95.00, "Scooter fuel", "travel", "Arun;Karan;Yogesh", "equal", ""),
    ("2026-01-03", "Yogesh", 150.00, "Water sports (Karan x2 rides)", "fun", "Karan;Yogesh", "shares", "Karan:2;Yogesh:1"),
    ("2026-01-04", "Divya", 210.75, "Seafood dinner", "food", "all", "equal", ""),
    ("2026-01-04", "Arun", 520.00, "Two hotel rooms night 2", "stay", "all", "equal", ""),
    ("2026-01-04", "Meera", 45.20, "Coffee and cake", "food", "Divya;Meera", "exact", "Divya:2210;Meera:2310"),
    ("2026-01-04", "Karan", 180.00, "Club entry", "fun", "all", "percent", "Arun:20;Divya:20;Karan:20;Meera:20;Yogesh:20"),
    ("2026-01-05", "Yogesh", 88.40, "Breakfast dosa run", "food", "all", "equal", ""),
    ("2026-01-05", "Divya", 260.00, "Souvenir shopping split", "shopping", "Divya;Meera", "equal", ""),
    ("2026-01-05", "Arun", 480.00, "Train tickets Goa-Madurai", "travel", "all", "equal", ""),
    ("2026-01-05", "Meera", 72.00, "Taxi to station", "travel", "all", "equal", ""),
]

with open("sample_data/expenses.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["date", "paid_by", "amount", "description", "category", "participants", "mode", "shares"])
    for date, paid_by, amount, desc, cat, parts, mode, shares in ROWS:
        w.writerow([date, paid_by, amount, desc, cat,
                    ";".join(PEOPLE) if parts == "all" else parts, mode, shares])
print("wrote sample_data/expenses.csv")
