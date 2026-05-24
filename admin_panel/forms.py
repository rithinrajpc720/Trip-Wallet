from django import forms
from .models import Currency, BudgetTemplate


class CurrencyForm(forms.ModelForm):
    class Meta:
        model = Currency
        fields = ['code', 'symbol', 'name', 'exchange_rate_to_inr', 'is_active']


class BudgetTemplateForm(forms.ModelForm):
    class Meta:
        model = BudgetTemplate
        fields = ['name', 'description', 'suggested_amount', 'duration_days', 'is_active']
