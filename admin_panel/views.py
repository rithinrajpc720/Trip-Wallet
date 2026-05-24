from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from django.http import JsonResponse
from datetime import timedelta
from django.utils import timezone

from accounts.decorators import admin_required
from accounts.models import Login
from .models import Currency, BudgetTemplate, CleansingLog
from .forms import CurrencyForm, BudgetTemplateForm
from expenses.models import ExpenseCategory, Expense
from expenses.forms import ExpenseCategoryForm
from trips.models import Trip
from coordinators.models import Coordinator
from travelers.models import Traveler
from complaints.models import Complaint
from feedback.models import Feedback


@admin_required
def admin_dashboard(request):
    total_amount = Expense.objects.aggregate(s=Sum('amount'))['s'] or 0
    open_complaints = Complaint.objects.filter(status='open').count()

    # chart data
    months_back = 6
    now = timezone.now()
    monthly_trips = []
    monthly_volume = []
    monthly_users = []
    for i in range(months_back, -1, -1):
        month_start = (now - timedelta(days=30 * i)).replace(day=1)
        next_month = (month_start + timedelta(days=32)).replace(day=1)
        monthly_trips.append({
            'label': month_start.strftime('%b'),
            'count': Trip.objects.filter(created_at__gte=month_start, created_at__lt=next_month).count(),
        })
        monthly_volume.append({
            'label': month_start.strftime('%b'),
            'amount': float(Expense.objects.filter(created_at__gte=month_start, created_at__lt=next_month).aggregate(s=Sum('amount'))['s'] or 0),
        })
        monthly_users.append({
            'label': month_start.strftime('%b'),
            'count': Login.objects.filter(created_at__gte=month_start, created_at__lt=next_month).count(),
        })

    cats = ExpenseCategory.objects.all()
    cat_data = []
    for c in cats:
        amt = Expense.objects.filter(category=c).aggregate(s=Sum('amount'))['s'] or 0
        if amt > 0:
            cat_data.append({'name': c.name, 'icon': c.icon, 'color': c.color, 'amount': float(amt)})

    ctx = {
        'kpi': {
            'active_trips': Trip.objects.filter(status='active').count(),
            'total_expenses': Expense.objects.count(),
            'total_amount': total_amount,
            'active_users': Login.objects.filter(is_active=True).count(),
            'complaints': open_complaints,
            'feedback': Feedback.objects.count(),
        },
        'monthly_trips': monthly_trips,
        'monthly_volume': monthly_volume,
        'monthly_users': monthly_users,
        'cat_data': cat_data,
        'recent_activity': Expense.objects.select_related('trip', 'paid_by', 'category').order_by('-created_at')[:10],
    }
    return render(request, 'admin-dashboard.html', ctx)


@admin_required
def admin_params(request):
    categories = ExpenseCategory.objects.all()
    currencies = Currency.objects.all()
    templates = BudgetTemplate.objects.all()
    return render(request, 'admin-params.html', {
        'categories': categories,
        'currencies': currencies,
        'templates': templates,
    })


@admin_required
def category_create(request):
    if request.method == 'POST':
        form = ExpenseCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created.')
        else:
            messages.error(request, 'Invalid data.')
    return redirect('admin_params')


@admin_required
def category_update(request, pk):
    cat = get_object_or_404(ExpenseCategory, pk=pk)
    if request.method == 'POST':
        form = ExpenseCategoryForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated.')
    return redirect('admin_params')


@admin_required
def category_delete(request, pk):
    cat = get_object_or_404(ExpenseCategory, pk=pk)
    cat.delete()
    messages.success(request, 'Category deleted.')
    return redirect('admin_params')


@admin_required
def currency_create(request):
    if request.method == 'POST':
        form = CurrencyForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Currency added.')
    return redirect('admin_params')


@admin_required
def currency_update(request, pk):
    cur = get_object_or_404(Currency, pk=pk)
    if request.method == 'POST':
        form = CurrencyForm(request.POST, instance=cur)
        if form.is_valid():
            form.save()
            messages.success(request, 'Currency updated.')
    return redirect('admin_params')


@admin_required
def currency_delete(request, pk):
    cur = get_object_or_404(Currency, pk=pk)
    cur.delete()
    messages.success(request, 'Currency removed.')
    return redirect('admin_params')


@admin_required
def template_create(request):
    if request.method == 'POST':
        form = BudgetTemplateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Template created.')
    return redirect('admin_params')


@admin_required
def template_update(request, pk):
    tpl = get_object_or_404(BudgetTemplate, pk=pk)
    if request.method == 'POST':
        form = BudgetTemplateForm(request.POST, instance=tpl)
        if form.is_valid():
            form.save()
            messages.success(request, 'Template updated.')
    return redirect('admin_params')


@admin_required
def template_delete(request, pk):
    tpl = get_object_or_404(BudgetTemplate, pk=pk)
    tpl.delete()
    messages.success(request, 'Template removed.')
    return redirect('admin_params')


@admin_required
def admin_telemetry(request):
    # Build telemetry data
    last_30 = timezone.now() - timedelta(days=30)
    daily_logins = []
    daily_expenses = []
    for i in range(30, -1, -1):
        day = timezone.now() - timedelta(days=i)
        d_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        d_end = d_start + timedelta(days=1)
        daily_logins.append({
            'label': d_start.strftime('%d %b'),
            'count': Login.objects.filter(created_at__gte=d_start, created_at__lt=d_end).count(),
        })
        daily_expenses.append({
            'label': d_start.strftime('%d %b'),
            'count': Expense.objects.filter(created_at__gte=d_start, created_at__lt=d_end).count(),
        })

    ctx = {
        'total_users': Login.objects.count(),
        'travelers': Traveler.objects.count(),
        'coordinators': Coordinator.objects.count(),
        'total_trips': Trip.objects.count(),
        'total_expenses': Expense.objects.count(),
        'daily_logins': daily_logins,
        'daily_expenses': daily_expenses,
    }
    return render(request, 'admin-telemetry.html', ctx)


@admin_required
def admin_trips(request):
    trips = Trip.objects.select_related('coordinator').all()
    rows = []
    for t in trips:
        rows.append({
            'trip': t,
            'participant_count': t.tripparticipant_set.filter(is_active=True).count(),
            'total_spent': t.get_total_spent(),
        })
    return render(request, 'admin-trips.html', {'rows': rows})


@admin_required
def admin_trip_view(request, trip_id):
    trip = get_object_or_404(Trip, pk=trip_id)
    overview = {
        'trip': trip,
        'participants': trip.tripparticipant_set.filter(is_active=True).select_related('traveler'),
        'total_spent': trip.get_total_spent(),
        'budget_used': trip.get_budget_used_percent(),
        'expense_count': trip.expenses.count(),
    }
    return JsonResponse({
        'trip_name': trip.trip_name,
        'destination': trip.destination,
        'coordinator': trip.coordinator.full_name,
        'participants': overview['participants'].count(),
        'budget': trip.total_budget,
        'spent': overview['total_spent'],
        'used_pct': overview['budget_used'],
        'status': trip.status,
        'expense_count': overview['expense_count'],
    })


@admin_required
def admin_cleansing(request):
    cutoff = timezone.now() - timedelta(days=365)
    archivable = Trip.objects.filter(end_date__lt=cutoff.date()).exclude(status='archived')
    archived = Trip.objects.filter(status='archived')
    logs = CleansingLog.objects.all()[:50]
    return render(request, 'admin-cleansing.html', {
        'archivable': archivable,
        'archived': archived,
        'logs': logs,
    })


@admin_required
def cleansing_archive(request, trip_id):
    trip = get_object_or_404(Trip, pk=trip_id)
    trip.status = 'archived'
    trip.save()
    CleansingLog.objects.create(
        action='archive', target_type='trip', target_id=trip.trip_id,
        description=f'Archived trip: {trip.trip_name}',
    )
    messages.success(request, f'Trip "{trip.trip_name}" archived.')
    return redirect('admin_cleansing')


@admin_required
def cleansing_purge(request, trip_id):
    trip = get_object_or_404(Trip, pk=trip_id)
    name = trip.trip_name
    CleansingLog.objects.create(
        action='purge', target_type='trip', target_id=trip.trip_id,
        description=f'Purged trip: {name}',
    )
    trip.delete()
    messages.success(request, f'Trip "{name}" purged.')
    return redirect('admin_cleansing')
