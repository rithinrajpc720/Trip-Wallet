from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('params/', views.admin_params, name='admin_params'),
    path('params/category/create/', views.category_create, name='category_create'),
    path('params/category/<int:pk>/update/', views.category_update, name='category_update'),
    path('params/category/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('params/currency/create/', views.currency_create, name='currency_create'),
    path('params/currency/<int:pk>/update/', views.currency_update, name='currency_update'),
    path('params/currency/<int:pk>/delete/', views.currency_delete, name='currency_delete'),
    path('params/template/create/', views.template_create, name='template_create'),
    path('params/template/<int:pk>/update/', views.template_update, name='template_update'),
    path('params/template/<int:pk>/delete/', views.template_delete, name='template_delete'),
    path('telemetry/', views.admin_telemetry, name='admin_telemetry'),
    path('trips/', views.admin_trips, name='admin_trips'),
    path('trips/<int:trip_id>/view/', views.admin_trip_view, name='admin_trip_view'),
    path('cleansing/', views.admin_cleansing, name='admin_cleansing'),
    path('cleansing/<int:trip_id>/archive/', views.cleansing_archive, name='cleansing_archive'),
    path('cleansing/<int:trip_id>/purge/', views.cleansing_purge, name='cleansing_purge'),
]
