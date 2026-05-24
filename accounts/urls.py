from django.urls import path
from . import views

urlpatterns = [
    path('traveler/register/', views.traveler_register, name='traveler_register'),
    path('traveler/login/', views.traveler_login, name='traveler_login'),
    path('coordinator/register/', views.coordinator_register, name='coordinator_register'),
    path('coordinator/login/', views.coordinator_login, name='coordinator_login'),
    path('admin/login/', views.admin_login, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', views.password_reset_request, name='password_reset_request'),
    path('forgot-password/otp/', views.password_reset_otp, name='password_reset_otp'),
    path('forgot-password/confirm/', views.password_reset_confirm, name='password_reset_confirm'),
]
