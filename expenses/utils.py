"""Balance calculation, debt simplification, settlement matrix utilities."""
from collections import defaultdict
from django.db.models import Sum
from .models import Expense, ExpenseSplit
from trips.models import Trip, TripParticipant


def calculate_balances(trip_id):
    """Returns dict {login_id: net_balance} for a trip.
    Positive = others owe this user; Negative = this user owes others.
    """
    balances = defaultdict(float)
    expenses = Expense.objects.filter(trip_id=trip_id).prefetch_related('splits')
    for exp in expenses:
        balances[exp.paid_by_id] += float(exp.amount)
        for split in exp.splits.all():
            balances[split.participant_id] -= float(split.amount_owed)
    # Round
    return {k: round(v, 2) for k, v in balances.items()}


def calculate_user_paid(trip_id, login_id):
    total = Expense.objects.filter(trip_id=trip_id, paid_by_id=login_id).aggregate(s=Sum('amount'))['s']
    return float(total or 0)


def calculate_user_owed(trip_id, login_id):
    """Total amount this user owes for the trip (across all splits)."""
    total = ExpenseSplit.objects.filter(
        expense__trip_id=trip_id, participant_id=login_id
    ).aggregate(s=Sum('amount_owed'))['s']
    return float(total or 0)


def simplify_debts(balances):
    """Standard greedy debt simplification.
    Input: {login_id: net_balance}. Output: list of (debtor_id, creditor_id, amount).
    """
    creditors = []  # positive balance (owed money)
    debtors = []    # negative balance (owes money)
    for uid, bal in balances.items():
        if bal > 0.01:
            creditors.append([uid, bal])
        elif bal < -0.01:
            debtors.append([uid, -bal])
    creditors.sort(key=lambda x: -x[1])
    debtors.sort(key=lambda x: -x[1])
    transactions = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        debtor = debtors[i]
        creditor = creditors[j]
        amt = min(debtor[1], creditor[1])
        transactions.append((debtor[0], creditor[0], round(amt, 2)))
        debtor[1] -= amt
        creditor[1] -= amt
        if debtor[1] < 0.01:
            i += 1
        if creditor[1] < 0.01:
            j += 1
    return transactions


def get_settlement_matrix(trip_id):
    """Returns matrix as dict-of-dict {payer_id: {payee_id: amount}}.
    Uses ExpenseSplit data: who owes whom directly per expense.
    """
    matrix = defaultdict(lambda: defaultdict(float))
    expenses = Expense.objects.filter(trip_id=trip_id).select_related('paid_by').prefetch_related('splits')
    for exp in expenses:
        for split in exp.splits.all():
            if split.participant_id == exp.paid_by_id:
                continue
            matrix[split.participant_id][exp.paid_by_id] += float(split.amount_owed)
    # Net the matrix (so if A owes B 100 and B owes A 50, net A owes B 50)
    netted = defaultdict(lambda: defaultdict(float))
    seen = set()
    keys = list(matrix.keys())
    all_users = set(keys)
    for k in keys:
        all_users.update(matrix[k].keys())
    for a in all_users:
        for b in all_users:
            if a == b or (a, b) in seen or (b, a) in seen:
                continue
            ab = matrix[a].get(b, 0)
            ba = matrix[b].get(a, 0)
            if ab > ba:
                netted[a][b] = round(ab - ba, 2)
            elif ba > ab:
                netted[b][a] = round(ba - ab, 2)
            seen.add((a, b))
    return {k: dict(v) for k, v in netted.items()}


def build_expense_splits(expense, split_type, participants_data, trip_participants):
    """Create ExpenseSplit entries.
    participants_data:
      - equal: list of login_ids
      - percentage: list of {'login_id': X, 'percent': Y}
      - custom: list of {'login_id': X, 'amount': Y}
      - only_me: ignored (only payer)
    trip_participants: queryset/list of Login objects in trip
    """
    splits = []
    if split_type == 'only_me':
        splits.append(ExpenseSplit(expense=expense, participant=expense.paid_by, amount_owed=expense.amount))
    elif split_type == 'equal':
        ids = participants_data or [p.LOGIN_ID for p in trip_participants]
        if not ids:
            ids = [expense.paid_by_id]
        share = round(expense.amount / len(ids), 2)
        for lid in ids:
            from accounts.models import Login
            splits.append(ExpenseSplit(expense=expense, participant=Login.objects.get(LOGIN_ID=lid), amount_owed=share))
    elif split_type == 'percentage':
        from accounts.models import Login
        for entry in participants_data:
            lid = int(entry['login_id'])
            pct = float(entry['percent'])
            amt = round(expense.amount * pct / 100, 2)
            splits.append(ExpenseSplit(expense=expense, participant=Login.objects.get(LOGIN_ID=lid), amount_owed=amt))
    elif split_type == 'custom':
        from accounts.models import Login
        for entry in participants_data:
            lid = int(entry['login_id'])
            amt = float(entry['amount'])
            splits.append(ExpenseSplit(expense=expense, participant=Login.objects.get(LOGIN_ID=lid), amount_owed=amt))
    ExpenseSplit.objects.bulk_create(splits)
    return splits
