from django.urls import path
from . import views

urlpatterns = [
    path('pricing/', views.pricing, name='pricing'),
    path('checkout/<int:plan_id>/', views.checkout, name='checkout'),
    path('process/<int:plan_id>/', views.process_payment, name='process_payment'),
    path('success/<int:payment_id>/', views.payment_success, name='payment_success'),
    path('failed/<int:payment_id>/', views.payment_failed, name='payment_failed'),
    path('history/', views.payment_history, name='payment_history'),
    path('invoice/<int:payment_id>/', views.invoice_download, name='invoice_download'),
    path('subscription/', views.subscription_manage, name='subscription_manage'),
    path('subscription/cancel/', views.subscription_cancel, name='subscription_cancel'),
    # Admin
    path('admin/all/', views.admin_payments, name='admin_payments'),
    path('admin/subscriptions/', views.admin_subscriptions, name='admin_subscriptions'),
]
