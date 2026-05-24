from django.contrib import admin
from .models import ExpenseCategory, Expense, ExpenseSplit


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ('category_id', 'icon', 'name', 'color')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('expense_id', 'trip', 'paid_by', 'category', 'description', 'amount', 'date', 'split_type')
    list_filter = ('split_type', 'category')
    search_fields = ('description',)


@admin.register(ExpenseSplit)
class ExpenseSplitAdmin(admin.ModelAdmin):
    list_display = ('split_id', 'expense', 'participant', 'amount_owed', 'is_settled')
    list_filter = ('is_settled',)
