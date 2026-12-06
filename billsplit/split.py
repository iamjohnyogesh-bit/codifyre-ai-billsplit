"""Balance and settlement math. All amounts in integer cents."""


def owe_cents(expense):
    """Return {person: cents owed} for one expense, rounding to cents.

    Rounding remainder goes to the first participant so totals always
    match the expense amount exactly.
    """
    parts = expense.participants
    if expense.mode == "equal":
        base, rem = divmod(expense.amount_cents, len(parts))
        return {p: base + (1 if i < rem else 0) for i, p in enumerate(parts)}
    if expense.mode == "exact":
        return {p: expense.shares[p] for p in parts}
    if expense.mode == "shares":
        total = sum(expense.shares[p] for p in parts)
        raw = {p: expense.amount_cents * expense.shares[p] / total for p in parts}
    else:  # percent
        raw = {p: expense.amount_cents * expense.shares[p] / 100.0 for p in parts}
    cents = {p: int(round(v)) for p, v in raw.items()}
    drift = expense.amount_cents - sum(cents.values())
    cents[parts[0]] += drift  # absorb rounding drift (at most a few cents)
    return cents


def balances(group):
    """Net balance per member in cents: positive = is owed, negative = owes."""
    bal = {m: 0 for m in group.members}
    for e in group.expenses:
        for person, cents in owe_cents(e).items():
            bal[person] -= cents
        bal[e.paid_by] += e.amount_cents
    return bal


def settlements(bal):
    """Minimal greedy settlement plan from net balances.

    Returns a list of (debtor, creditor, cents) transfers. Greedy
    largest-debtor-to-largest-creditor matching: optimal for the common
    case and never more than n-1 transfers for n non-zero balances.
    """
    debtors = sorted(((m, -b) for m, b in bal.items() if b < 0), key=lambda x: -x[1])
    creditors = sorted(((m, b) for m, b in bal.items() if b > 0), key=lambda x: -x[1])
    plan = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        d_name, d_amt = debtors[i]
        c_name, c_amt = creditors[j]
        pay = min(d_amt, c_amt)
        plan.append((d_name, c_name, pay))
        debtors[i] = (d_name, d_amt - pay)
        creditors[j] = (c_name, c_amt - pay)
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1
    return plan
