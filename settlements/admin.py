from django.contrib import admin
from .models import Settlement, SettlementPayment


@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ('settlement_id', 'trip', 'payer', 'payee', 'amount', 'is_paid')
    list_filter = ('is_paid',)


@admin.register(SettlementPayment)
class SettlementPaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'settlement', 'amount', 'method', 'paid_at')
