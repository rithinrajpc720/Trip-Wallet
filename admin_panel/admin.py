from django.contrib import admin
from .models import Currency, BudgetTemplate, CleansingLog


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ('currency_id', 'code', 'symbol', 'name', 'exchange_rate_to_inr', 'is_active')


@admin.register(BudgetTemplate)
class BudgetTemplateAdmin(admin.ModelAdmin):
    list_display = ('template_id', 'name', 'suggested_amount', 'duration_days', 'is_active')


@admin.register(CleansingLog)
class CleansingLogAdmin(admin.ModelAdmin):
    list_display = ('log_id', 'action', 'target_type', 'target_id', 'performed_at')
