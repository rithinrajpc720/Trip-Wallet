from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.traveler_dashboard, name='traveler_dashboard'),
    path('trips/', views.traveler_trips, name='traveler_trips'),
    path('trips/join/', views.join_trip, name='join_trip'),
    path('trips/<int:trip_id>/', views.traveler_trip_detail, name='traveler_trip_detail'),
    path('expense/log/', views.log_expense, name='log_expense'),
    path('balances/', views.traveler_balances, name='traveler_balances'),
    path('balances/record-payment/', views.record_payment, name='record_payment'),
    path('budget/', views.traveler_budget, name='traveler_budget'),
    path('expenses/history/', views.expense_history, name='expense_history'),
    path('expenses/<int:expense_id>/edit/', views.expense_edit, name='expense_edit'),
    path('expenses/<int:expense_id>/delete/', views.expense_delete, name='expense_delete'),
    path('profile/', views.traveler_profile, name='traveler_profile'),
]
