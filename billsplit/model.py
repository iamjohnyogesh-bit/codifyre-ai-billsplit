"""Core data model. Money is integer cents everywhere."""
from dataclasses import dataclass, field


@dataclass
class Expense:
    """One shared expense.

    paid_by: who fronted the money.
    amount_cents: total in integer cents.
    split: how to divide among participants.
        mode "equal": split equally among `participants`
        mode "shares": `shares` maps person -> weight (e.g. 2 = double portion)
        mode "exact": `shares` maps person -> exact cents owed
        mode "percent": `shares` maps person -> percentage (must total 100)
    """
    paid_by: str
    amount_cents: int
    description: str
    participants: list
    mode: str = "equal"
    shares: dict = field(default_factory=dict)
    category: str = "general"
    date: str = ""

    def validate(self):
        if self.amount_cents < 0:
            raise ValueError(f"negative amount in {self.description!r}")
        if not self.participants:
            raise ValueError(f"no participants in {self.description!r}")
        if self.mode not in ("equal", "shares", "exact", "percent"):
            raise ValueError(f"unknown split mode {self.mode!r}")
        if self.mode in ("shares", "exact", "percent"):
            missing = [p for p in self.participants if p not in self.shares]
            if missing:
                raise ValueError(f"missing shares for {missing} in {self.description!r}")
        if self.mode == "exact":
            if sum(self.shares[p] for p in self.participants) != self.amount_cents:
                raise ValueError(f"exact shares do not add up in {self.description!r}")
        if self.mode == "percent":
            total = sum(self.shares[p] for p in self.participants)
            if abs(total - 100.0) > 0.001:
                raise ValueError(f"percent shares total {total}, not 100, in {self.description!r}")


@dataclass
class Group:
    name: str
    members: list
    expenses: list = field(default_factory=list)

    def add(self, expense: Expense):
        unknown = [p for p in [expense.paid_by] + expense.participants if p not in self.members]
        if unknown:
            raise ValueError(f"unknown members {unknown}")
        expense.validate()
        self.expenses.append(expense)

    def total_cents(self):
        return sum(e.amount_cents for e in self.expenses)
