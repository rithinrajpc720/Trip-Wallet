from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.coordinator_dashboard, name='coordinator_dashboard'),
    path('trips/', views.coordinator_trips, name='coordinator_trips'),
    path('trips/create/', views.trip_create, name='coordinator_trip_create'),
    path('trips/<int:trip_id>/edit/', views.trip_edit, name='coordinator_trip_edit'),
    path('trips/<int:trip_id>/', views.coordinator_trip_detail, name='coordinator_trip_detail'),
    path('trips/<int:trip_id>/participants/', views.coordinator_participants, name='coordinator_participants'),
    path('trips/<int:trip_id>/participants/<int:participant_id>/remove/', views.participant_remove, name='participant_remove'),
    path('trips/<int:trip_id>/transactions/', views.coordinator_transactions, name='coordinator_transactions'),
    path('trips/<int:trip_id>/transactions/export/', views.transactions_export, name='transactions_export'),
    path('trips/<int:trip_id>/settlements/', views.coordinator_settlements, name='coordinator_settlements'),
    path('trips/<int:trip_id>/settlements/create/', views.settlement_create, name='settlement_create'),
    path('settlements/<int:settlement_id>/mark-paid/', views.settlement_mark_paid, name='settlement_mark_paid'),
    path('trips/<int:trip_id>/performance/', views.coordinator_performance, name='coordinator_performance'),
    path('profile/', views.coordinator_profile, name='coordinator_profile'),
]
