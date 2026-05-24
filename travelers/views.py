from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta

from accounts.decorators import traveler_required
from accounts.models import Login
from .models import Traveler
from .forms import TravelerProfileForm
from trips.models import Trip, TripParticipant
from trips.forms import JoinTripForm
from expenses.models import Expense, ExpenseCategory, ExpenseSplit
from expenses.forms import ExpenseForm
from expenses.utils import calculate_balances, build_expense_splits, simplify_debts
from settlements.models import Settlement


def _get_traveler(request):
    return Traveler.objects.get(login=request.current_user)


def _user_trips(traveler):
    return Trip.objects.filter(tripparticipant__traveler=traveler, tripparticipant__is_active=True).distinct()


@traveler_required
def traveler_dashboard(request):
    traveler = _get_traveler(request)
    trips = _user_trips(traveler)
    active_trips = trips.filter(status__in=['planning', 'active'])
    my_login_id = traveler.login.LOGIN_ID

    my_total_spent = Expense.objects.filter(trip__in=trips, paid_by=traveler.login).aggregate(s=Sum('amount'))['s'] or 0

    # Aggregate balances across all trips
    total_owed_to_me = 0
    total_i_owe = 0
    trip_summaries = []
    for t in active_trips:
        balances = calculate_balances(t.trip_id)
        my_bal = balances.get(my_login_id, 0)
        if my_bal > 0:
            total_owed_to_me += my_bal
        elif my_bal < 0:
            total_i_owe += abs(my_bal)
        my_spent = Expense.objects.filter(trip=t, paid_by=traveler.login).aggregate(s=Sum('amount'))['s'] or 0
        trip_summaries.append({
            'trip': t,
            'my_spent': my_spent,
            'my_balance': my_bal,
        })

    recent = Expense.objects.filter(trip__in=trips).select_related('trip', 'paid_by', 'category').order_by('-created_at')[:8]

    return render(request, 'traveler-dashboard.html', {
        'traveler': traveler,
        'kpi': {
            'active_trips': active_trips.count(),
            'my_total_spent': my_total_spent,
            'owed_to_me': total_owed_to_me,
            'i_owe': total_i_owe,
        },
        'trip_summaries': trip_summaries,
        'recent': recent,
    })


@traveler_required
def traveler_trips(request):
    traveler = _get_traveler(request)
    status = request.GET.get('status', 'all')
    trips = _user_trips(traveler)
    if status == 'active':
        trips = trips.filter(status__in=['planning', 'active'])
    elif status == 'completed':
        trips = trips.filter(status='completed')
    elif status == 'archived':
        trips = trips.filter(status='archived')
    trip_cards = []
    for t in trips:
        my_spent = Expense.objects.filter(trip=t, paid_by=traveler.login).aggregate(s=Sum('amount'))['s'] or 0
        trip_cards.append({
            'trip': t,
            'participant_count': t.tripparticipant_set.filter(is_active=True).count(),
            'spent': t.get_total_spent(),
            'my_spent': my_spent,
            'used_pct': t.get_budget_used_percent(),
        })
    return render(request, 'traveler-trips.html', {
        'trip_cards': trip_cards,
        'status': status,
    })


@traveler_required
def join_trip(request):
    traveler = _get_traveler(request)
    if request.method == 'POST':
        form = JoinTripForm(request.POST)
        if form.is_valid():
            trip = Trip.objects.get(join_code=form.cleaned_data['join_code'])
            if TripParticipant.objects.filter(trip=trip, traveler=traveler).exists():
                messages.info(request, 'You are already part of this trip.')
            else:
                TripParticipant.objects.create(trip=trip, traveler=traveler)
                messages.success(request, f'✈️ Joined trip "{trip.trip_name}"!')
            return redirect('traveler_trip_detail', trip_id=trip.trip_id)
    else:
        form = JoinTripForm()
    return render(request, 'traveler-join-trip.html', {'form': form})


@traveler_required
def traveler_trip_detail(request, trip_id):
    traveler = _get_traveler(request)
    trip = get_object_or_404(Trip, pk=trip_id)
    if not TripParticipant.objects.filter(trip=trip, traveler=traveler, is_active=True).exists():
        messages.error(request, 'You are not part of this trip.')
        return redirect('traveler_trips')

    my_login = traveler.login
    my_expenses = Expense.objects.filter(trip=trip, paid_by=my_login).select_related('category')
    my_spent = my_expenses.aggregate(s=Sum('amount'))['s'] or 0

    balances = calculate_balances(trip.trip_id)
    my_balance = balances.get(my_login.LOGIN_ID, 0)

    # All participant balances
    participants = trip.tripparticipant_set.filter(is_active=True).select_related('traveler__login')
    user_names = {trip.coordinator.login.LOGIN_ID: trip.coordinator.full_name}
    for p in participants:
        user_names[p.traveler.login.LOGIN_ID] = p.traveler.full_name

    group_balances = []
    for uid, bal in balances.items():
        group_balances.append({'name': user_names.get(uid, '?'), 'balance': bal})

    # Personal debt vector (whom do I owe / who owes me)
    simplified = simplify_debts(balances)
    my_owes = []
    owes_me = []
    for d, c, a in simplified:
        if d == my_login.LOGIN_ID:
            my_owes.append({'name': user_names.get(c, '?'), 'amount': a})
        elif c == my_login.LOGIN_ID:
            owes_me.append({'name': user_names.get(d, '?'), 'amount': a})

    # My category breakdown
    cat_breakdown = []
    for cat in ExpenseCategory.objects.all():
        amt = my_expenses.filter(category=cat).aggregate(s=Sum('amount'))['s'] or 0
        if amt > 0:
            cat_breakdown.append({'cat': cat, 'amount': float(amt)})

    return render(request, 'traveler-trip-detail.html', {
        'trip': trip,
        'my_expenses': my_expenses,
        'my_spent': my_spent,
        'my_balance': my_balance,
        'group_balances': group_balances,
        'my_owes': my_owes,
        'owes_me': owes_me,
        'cat_breakdown': cat_breakdown,
        'user_names': user_names,
    })


@traveler_required
def log_expense(request):
    traveler = _get_traveler(request)
    trips = _user_trips(traveler).filter(status__in=['planning', 'active'])
    categories = ExpenseCategory.objects.all()
    recent = Expense.objects.filter(paid_by=traveler.login).select_related('trip', 'category').order_by('-created_at')[:5]

    if request.method == 'POST':
        trip = get_object_or_404(Trip, pk=request.POST.get('trip'))
        if not TripParticipant.objects.filter(trip=trip, traveler=traveler, is_active=True).exists():
            messages.error(request, 'You are not part of this trip.')
            return redirect('log_expense')

        category_id = request.POST.get('category') or None
        cat = ExpenseCategory.objects.filter(pk=category_id).first() if category_id else None
        split_type = request.POST.get('split_type', 'equal')
        paid_by_id = int(request.POST.get('paid_by') or traveler.login.LOGIN_ID)
        try:
            paid_by = Login.objects.get(LOGIN_ID=paid_by_id)
        except Login.DoesNotExist:
            paid_by = traveler.login

        expense = Expense.objects.create(
            trip=trip,
            paid_by=paid_by,
            category=cat,
            description=request.POST.get('description', ''),
            amount=float(request.POST.get('amount', 0)),
            currency=trip.base_currency,
            split_type=split_type,
            date=request.POST.get('date') or timezone.now().date(),
            notes=request.POST.get('notes', ''),
        )

        # Get participants (including coordinator)
        participants_logins = [p.traveler.login for p in trip.tripparticipant_set.filter(is_active=True).select_related('traveler__login')]
        participants_logins.append(trip.coordinator.login)

        # Build splits
        if split_type == 'equal':
            ids = request.POST.getlist('split_user_ids')
            ids = [int(i) for i in ids] if ids else [pl.LOGIN_ID for pl in participants_logins]
            build_expense_splits(expense, 'equal', ids, participants_logins)
        elif split_type == 'percentage':
            data = []
            for pl in participants_logins:
                pct = request.POST.get(f'percent_{pl.LOGIN_ID}')
                if pct:
                    try:
                        pct_f = float(pct)
                        if pct_f > 0:
                            data.append({'login_id': pl.LOGIN_ID, 'percent': pct_f})
                    except ValueError:
                        pass
            build_expense_splits(expense, 'percentage', data, participants_logins)
        elif split_type == 'custom':
            data = []
            for pl in participants_logins:
                amt = request.POST.get(f'amount_{pl.LOGIN_ID}')
                if amt:
                    try:
                        amt_f = float(amt)
                        if amt_f > 0:
                            data.append({'login_id': pl.LOGIN_ID, 'amount': amt_f})
                    except ValueError:
                        pass
            build_expense_splits(expense, 'custom', data, participants_logins)
        else:  # only_me
            build_expense_splits(expense, 'only_me', [], participants_logins)

        messages.success(request, '✈️ Expense logged!')
        return redirect('log_expense')

    return render(request, 'traveler-expense.html', {
        'trips': trips,
        'categories': categories,
        'recent': recent,
        'today': timezone.now().date(),
    })


@traveler_required
def traveler_balances(request):
    traveler = _get_traveler(request)
    trips = _user_trips(traveler).filter(status__in=['planning', 'active', 'completed'])
    my_login_id = traveler.login.LOGIN_ID

    cards = []
    for t in trips:
        balances = calculate_balances(t.trip_id)
        my_bal = balances.get(my_login_id, 0)

        participants = t.tripparticipant_set.filter(is_active=True).select_related('traveler__login')
        user_names = {t.coordinator.login.LOGIN_ID: t.coordinator.full_name}
        for p in participants:
            user_names[p.traveler.login.LOGIN_ID] = p.traveler.full_name

        simplified = simplify_debts(balances)
        i_owe = []
        owed_to_me = []
        for d, c, a in simplified:
            if d == my_login_id:
                i_owe.append({'name': user_names.get(c, '?'), 'amount': a, 'creditor_id': c})
            elif c == my_login_id:
                owed_to_me.append({'name': user_names.get(d, '?'), 'amount': a, 'debtor_id': d})
        cards.append({
            'trip': t,
            'my_balance': my_bal,
            'i_owe': i_owe,
            'owed_to_me': owed_to_me,
        })

    history = Settlement.objects.filter(
        trip__in=trips
    ).filter(
        payer=traveler.login
    ).select_related('trip', 'payee') | Settlement.objects.filter(
        trip__in=trips, payee=traveler.login
    ).select_related('trip', 'payer')
    history = history.order_by('-created_at')[:30]

    return render(request, 'traveler-balances.html', {
        'cards': cards,
        'history': history,
        'my_login_id': my_login_id,
    })


@traveler_required
def record_payment(request):
    traveler = _get_traveler(request)
    if request.method == 'POST':
        trip_id = int(request.POST.get('trip_id'))
        creditor_id = int(request.POST.get('creditor_id'))
        amount = float(request.POST.get('amount'))
        trip = get_object_or_404(Trip, pk=trip_id)
        Settlement.objects.create(
            trip=trip,
            payer=traveler.login,
            payee_id=creditor_id,
            amount=amount,
            is_paid=True,
            paid_at=timezone.now(),
            notes='Marked paid by traveler',
        )
        messages.success(request, '💰 Payment recorded!')
    return redirect('traveler_balances')


@traveler_required
def traveler_budget(request):
    traveler = _get_traveler(request)
    trips = _user_trips(traveler).filter(status__in=['planning', 'active'])

    cards = []
    for t in trips:
        my_expenses = Expense.objects.filter(trip=t, paid_by=traveler.login)
        my_spent = my_expenses.aggregate(s=Sum('amount'))['s'] or 0
        total_spent = t.get_total_spent()

        cat_data = []
        for cat in ExpenseCategory.objects.all():
            amt = Expense.objects.filter(trip=t, category=cat).aggregate(s=Sum('amount'))['s'] or 0
            if amt > 0:
                cat_data.append({'name': cat.name, 'icon': cat.icon, 'color': cat.color, 'amount': float(amt)})

        # Daily trend
        daily = []
        days_elapsed = max(1, (timezone.now().date() - t.start_date).days + 1)
        days_total = max(1, (t.end_date - t.start_date).days + 1)
        burn_rate = total_spent / days_elapsed if days_elapsed > 0 else 0
        days_to_exceed = None
        if burn_rate > 0 and t.total_budget > total_spent:
            days_to_exceed = int((t.total_budget - total_spent) / burn_rate)

        cards.append({
            'trip': t,
            'my_spent': my_spent,
            'total_spent': total_spent,
            'budget': t.total_budget,
            'remaining': max(0, t.total_budget - total_spent),
            'over_budget': total_spent > t.total_budget,
            'used_pct': t.get_budget_used_percent(),
            'cat_data': cat_data,
            'days_elapsed': days_elapsed,
            'days_total': days_total,
            'days_to_exceed': days_to_exceed,
        })

    return render(request, 'traveler-budget.html', {'cards': cards})


@traveler_required
def expense_history(request):
    traveler = _get_traveler(request)
    expenses = Expense.objects.filter(paid_by=traveler.login).select_related('trip', 'category').order_by('-date')

    trip_filter = request.GET.get('trip')
    cat_filter = request.GET.get('category')
    if trip_filter:
        expenses = expenses.filter(trip_id=trip_filter)
    if cat_filter:
        expenses = expenses.filter(category_id=cat_filter)

    return render(request, 'traveler-expense-history.html', {
        'expenses': expenses,
        'trips': _user_trips(traveler),
        'categories': ExpenseCategory.objects.all(),
    })


@traveler_required
def expense_edit(request, expense_id):
    traveler = _get_traveler(request)
    expense = get_object_or_404(Expense, pk=expense_id, paid_by=traveler.login)
    if request.method == 'POST':
        expense.description = request.POST.get('description', expense.description)
        expense.amount = float(request.POST.get('amount', expense.amount))
        expense.notes = request.POST.get('notes', expense.notes)
        cat_id = request.POST.get('category')
        if cat_id:
            expense.category_id = int(cat_id)
        expense.save()
        messages.success(request, '✏️ Expense updated.')
    return redirect('expense_history')


@traveler_required
def expense_delete(request, expense_id):
    traveler = _get_traveler(request)
    expense = get_object_or_404(Expense, pk=expense_id, paid_by=traveler.login)
    expense.delete()
    messages.success(request, '🗑️ Expense deleted.')
    return redirect('expense_history')


@traveler_required
def traveler_profile(request):
    traveler = _get_traveler(request)
    if request.method == 'POST':
        form = TravelerProfileForm(request.POST, instance=traveler)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('traveler_profile')
    else:
        form = TravelerProfileForm(instance=traveler)
    return render(request, 'traveler-profile.html', {'form': form, 'traveler': traveler})
