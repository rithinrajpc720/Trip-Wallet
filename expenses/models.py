from django.db import models
from accounts.models import Login
from trips.models import Trip


class ExpenseCategory(models.Model):
    category_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(max_length=10, default='📦')
    color = models.CharField(max_length=7, default='#FF6B35')
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'expense_category'
        ordering = ['name']

    def __str__(self):
        return f"{self.icon} {self.name}"


class Expense(models.Model):
    SPLIT_TYPES = [
        ('equal', 'Equal'),
        ('percentage', 'Percentage'),
        ('custom', 'Custom'),
        ('only_me', 'Only Me'),
    ]
    expense_id = models.AutoField(primary_key=True)
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='expenses')
    paid_by = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='expenses_paid')
    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.CharField(max_length=200)
    amount = models.FloatField()
    currency = models.CharField(max_length=5, default='INR')
    split_type = models.CharField(max_length=20, choices=SPLIT_TYPES, default='equal')
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'expense'
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.description} - {self.amount}"


class ExpenseSplit(models.Model):
    split_id = models.AutoField(primary_key=True)
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, related_name='splits')
    participant = models.ForeignKey(Login, on_delete=models.CASCADE)
    amount_owed = models.FloatField()
    is_settled = models.BooleanField(default=False)

    class Meta:
        db_table = 'expense_split'

    def __str__(self):
        return f"{self.participant.username} owes {self.amount_owed}"
