from django.contrib import admin
from .models import SubscriptionPlan, UserSubscription, Payment


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('plan_id', 'icon', 'name', 'code', 'price_inr', 'duration_days', 'is_active', 'sort_order')
    list_filter = ('is_active',)
    search_fields = ('name', 'code')


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('subscription_id', 'user', 'plan', 'started_at', 'expires_at', 'is_active', 'auto_renew')
    list_filter = ('is_active', 'plan')
    search_fields = ('user__username',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'transaction_id', 'user', 'plan', 'amount', 'status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'is_demo')
    search_fields = ('transaction_id', 'user__username')
    readonly_fields = ('transaction_id', 'created_at')
