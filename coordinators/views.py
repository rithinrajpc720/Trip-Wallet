from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Q
from django.http import HttpResponse
import csv

from accounts.decorators import coordinator_required
from accounts.models import Login
from .models import Coordinator
from .forms import CoordinatorProfileForm
from trips.models import Trip, TripParticipant
from trips.forms import TripForm
from expenses.models import Expense, ExpenseCategory
from expenses.utils import calculate_balances, simplify_debts, get_settlement_matrix
from settlements.models import Settlement


def _get_coordinator(request):
    return Coordinator.objects.get(login=request.current_user)


@coordinator_required
def coordinator_dashboard(request):
    coord = _get_coordinator(request)
    trips = Trip.objects.filter(coordinator=coord)
    active_trips = trips.filter(status__in=['planning', 'active'])
    total_budget = trips.aggregate(s=Sum('total_budget'))['s'] or 0
    total_participants = TripParticipant.objects.filter(trip__coordinator=coord, is_active=True).values('traveler').distinct().count()
    pending_settlements = Settlement.objects.filter(trip__coordinator=coord, is_paid=False).count()

    trip_cards = []
    for t in active_trips:
        trip_cards.append({
            'trip': t,
            'participant_count': t.tripparticipant_set.filter(is_active=True).count(),
            'spent': t.get_total_spent(),
            'used_pct': t.get_budget_used_percent(),
        })

    recent_expenses = Expense.objects.filter(trip__coordinator=coord).select_related('trip', 'paid_by', 'category').order_by('-created_at')[:10]

    return render(request, 'coordinator-dashboard.html', {
        'coord': coord,
        'kpi': {
            'active_trips': active_trips.count(),
            'total_budget': total_budget,
            'total_participants': total_participants,
            'pending_settlements': pending_settlements,
        },
        'trip_cards': trip_cards,
        'recent_expenses': recent_expenses,
    })


@coordinator_required
def coordinator_trips(request):
    coord = _get_coordinator(request)
    status = request.GET.get('status', 'all')
    trips = Trip.objects.filter(coordinator=coord)
    if status == 'active':
        trips = trips.filter(status__in=['planning', 'active'])
    elif status == 'completed':
        trips = trips.filter(status='completed')
    elif status == 'archived':
        trips = trips.filter(status='archived')
    trip_cards = []
    for t in trips:
        trip_cards.append({
            'trip': t,
            'participant_count': t.tripparticipant_set.filter(is_active=True).count(),
            'spent': t.get_total_spent(),
            'used_pct': t.get_budget_used_percent(),
        })
    return render(request, 'coordinator-trips.html', {
        'trip_cards': trip_cards,
        'status': status,
    })


@coordinator_required
def trip_create(request):
    coord = _get_coordinator(request)
    if request.method == 'POST':
        form = TripForm(request.POST)
        if form.is_valid():
            trip = form.save(commit=False)
            trip.coordinator = coord
            trip.save()
            messages.success(request, f'🗺️ Trip "{trip.trip_name}" created! Join code: {trip.join_code}')
            return redirect('coordinator_trip_detail', trip_id=trip.trip_id)
    else:
        form = TripForm()
    return render(request, 'coordinator-trip-form.html', {'form': form, 'edit': False})


@coordinator_required
def trip_edit(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    if request.method == 'POST':
        form = TripForm(request.POST, instance=trip)
        if form.is_valid():
            form.save()
            messages.success(request, 'Trip updated.')
            return redirect('coordinator_trip_detail', trip_id=trip.trip_id)
    else:
        form = TripForm(instance=trip)
    return render(request, 'coordinator-trip-form.html', {'form': form, 'edit': True, 'trip': trip})


@coordinator_required
def coordinator_trip_detail(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    participants = trip.tripparticipant_set.filter(is_active=True).select_related('traveler', 'traveler__login')
    expenses = trip.expenses.select_related('paid_by', 'category').all()
    balances = calculate_balances(trip.trip_id)

    # Per-participant balance summary
    participant_summary = []
    for p in participants:
        lid = p.traveler.login.LOGIN_ID
        participant_summary.append({
            'traveler': p.traveler,
            'login_id': lid,
            'balance': balances.get(lid, 0),
        })

    # Category budget breakdown
    cat_breakdown = []
    for cat in ExpenseCategory.objects.all():
        amt = expenses.filter(category=cat).aggregate(s=Sum('amount'))['s'] or 0
        if amt > 0:
            cat_breakdown.append({'cat': cat, 'amount': float(amt)})

    # Settlement matrix
    matrix = get_settlement_matrix(trip.trip_id)
    user_names = {}
    for p in participants:
        user_names[p.traveler.login.LOGIN_ID] = p.traveler.full_name
    user_names[trip.coordinator.login.LOGIN_ID] = trip.coordinator.full_name

    # Simplified debts
    simplified = simplify_debts(balances)
    simplified_named = [(user_names.get(d, '?'), user_names.get(c, '?'), a) for d, c, a in simplified]

    return render(request, 'coordinator-trip-detail.html', {
        'trip': trip,
        'participants': participants,
        'expenses': expenses,
        'participant_summary': participant_summary,
        'cat_breakdown': cat_breakdown,
        'spent': trip.get_total_spent(),
        'used_pct': trip.get_budget_used_percent(),
        'matrix': matrix,
        'user_names': user_names,
        'simplified_debts': simplified_named,
    })


@coordinator_required
def coordinator_participants(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    participants = trip.tripparticipant_set.filter(is_active=True).select_related('traveler', 'traveler__login')
    balances = calculate_balances(trip.trip_id)
    rows = []
    for p in participants:
        lid = p.traveler.login.LOGIN_ID
        total_spent = Expense.objects.filter(trip=trip, paid_by_id=lid).aggregate(s=Sum('amount'))['s'] or 0
        rows.append({
            'p': p,
            'balance': balances.get(lid, 0),
            'total_spent': total_spent,
        })
    return render(request, 'coordinator-participants.html', {
        'trip': trip,
        'rows': rows,
    })


@coordinator_required
def participant_remove(request, trip_id, participant_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    p = get_object_or_404(TripParticipant, pk=participant_id, trip=trip)
    balances = calculate_balances(trip.trip_id)
    if abs(balances.get(p.traveler.login.LOGIN_ID, 0)) > 0.01:
        messages.error(request, 'Cannot remove participant with unsettled balance.')
    else:
        p.is_active = False
        p.save()
        messages.success(request, f'{p.traveler.full_name} removed from trip.')
    return redirect('coordinator_participants', trip_id=trip_id)


@coordinator_required
def coordinator_transactions(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    expenses = trip.expenses.select_related('paid_by', 'category').all()

    # Filters
    cat_filter = request.GET.get('category')
    payer_filter = request.GET.get('payer')
    if cat_filter:
        expenses = expenses.filter(category_id=cat_filter)
    if payer_filter:
        expenses = expenses.filter(paid_by_id=payer_filter)

    categories = ExpenseCategory.objects.all()
    participants = trip.tripparticipant_set.filter(is_active=True).select_related('traveler__login')

    return render(request, 'coordinator-transactions.html', {
        'trip': trip,
        'expenses': expenses,
        'categories': categories,
        'participants': participants,
    })


@coordinator_required
def transactions_export(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="trip-{trip.trip_id}-transactions.csv"'
    writer = csv.writer(response)
    writer.writerow(['#', 'Date', 'Payer', 'Category', 'Description', 'Amount', 'Currency', 'Split Type', 'Notes'])
    for i, e in enumerate(trip.expenses.select_related('paid_by', 'category').all(), start=1):
        writer.writerow([
            i, e.date, e.paid_by.username, e.category.name if e.category else '',
            e.description, e.amount, e.currency, e.split_type, e.notes,
        ])
    return response


@coordinator_required
def coordinator_settlements(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    balances = calculate_balances(trip.trip_id)
    matrix = get_settlement_matrix(trip.trip_id)

    # Names map
    user_names = {}
    participants = trip.tripparticipant_set.filter(is_active=True).select_related('traveler__login')
    for p in participants:
        user_names[p.traveler.login.LOGIN_ID] = p.traveler.full_name
    user_names[trip.coordinator.login.LOGIN_ID] = trip.coordinator.full_name

    simplified = simplify_debts(balances)
    simplified_named = [
        {'debtor': user_names.get(d, '?'), 'creditor': user_names.get(c, '?'), 'amount': a, 'debtor_id': d, 'creditor_id': c}
        for d, c, a in simplified
    ]

    # Matrix as list of dicts for template
    matrix_rows = []
    user_ids = list(user_names.keys())
    for payer in user_ids:
        row = {'name': user_names.get(payer), 'cells': []}
        for payee in user_ids:
            row['cells'].append({
                'amount': matrix.get(payer, {}).get(payee, 0) if payer != payee else None,
                'is_self': payer == payee,
            })
        matrix_rows.append(row)

    settlements = Settlement.objects.filter(trip=trip).select_related('payer', 'payee').order_by('-created_at')

    return render(request, 'coordinator-settlements.html', {
        'trip': trip,
        'simplified': simplified_named,
        'matrix_rows': matrix_rows,
        'matrix_headers': [user_names.get(uid) for uid in user_ids],
        'settlements': settlements,
        'user_names': user_names,
    })


@coordinator_required
def settlement_create(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    if request.method == 'POST':
        payer_id = int(request.POST.get('payer_id'))
        payee_id = int(request.POST.get('payee_id'))
        amount = float(request.POST.get('amount'))
        Settlement.objects.create(
            trip=trip,
            payer_id=payer_id,
            payee_id=payee_id,
            amount=amount,
        )
        messages.success(request, '💰 Settlement recorded.')
    return redirect('coordinator_settlements', trip_id=trip_id)


@coordinator_required
def settlement_mark_paid(request, settlement_id):
    s = get_object_or_404(Settlement, pk=settlement_id)
    coord = _get_coordinator(request)
    if s.trip.coordinator != coord:
        messages.error(request, 'Not authorized.')
        return redirect('coordinator_dashboard')
    from django.utils import timezone
    s.is_paid = True
    s.paid_at = timezone.now()
    s.save()
    messages.success(request, '💰 Payment settled!')
    return redirect('coordinator_settlements', trip_id=s.trip.trip_id)


@coordinator_required
def coordinator_performance(request, trip_id):
    coord = _get_coordinator(request)
    trip = get_object_or_404(Trip, pk=trip_id, coordinator=coord)
    expenses = trip.expenses.all()

    # Category breakdown
    cat_data = []
    for cat in ExpenseCategory.objects.all():
        amt = expenses.filter(category=cat).aggregate(s=Sum('amount'))['s'] or 0
        if amt > 0:
            cat_data.append({'name': cat.name, 'icon': cat.icon, 'color': cat.color, 'amount': float(amt)})

    # Daily spend
    daily = []
    if expenses.exists():
        from datetime import timedelta
        start = trip.start_date
        end = trip.end_date
        cur = start
        while cur <= end:
            amt = expenses.filter(date=cur).aggregate(s=Sum('amount'))['s'] or 0
            daily.append({'label': cur.strftime('%d %b'), 'amount': float(amt)})
            cur = cur + timedelta(days=1)
            if len(daily) > 60:
                break

    return render(request, 'coordinator-performance.html', {
        'trip': trip,
        'cat_data': cat_data,
        'daily': daily,
        'total_spent': trip.get_total_spent(),
        'used_pct': trip.get_budget_used_percent(),
    })


@coordinator_required
def coordinator_profile(request):
    coord = _get_coordinator(request)
    if request.method == 'POST':
        form = CoordinatorProfileForm(request.POST, instance=coord)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('coordinator_profile')
    else:
        form = CoordinatorProfileForm(instance=coord)
    return render(request, 'coordinator-profile.html', {'form': form, 'coord': coord})
