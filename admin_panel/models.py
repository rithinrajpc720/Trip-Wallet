from django.db import models


class Currency(models.Model):
    currency_id = models.AutoField(primary_key=True)
    code = models.CharField(max_length=5, unique=True)
    symbol = models.CharField(max_length=5)
    name = models.CharField(max_length=50, default='')
    exchange_rate_to_inr = models.FloatField(default=1.0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'currency'
        ordering = ['code']

    def __str__(self):
        return f"{self.code} ({self.symbol})"


class BudgetTemplate(models.Model):
    template_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200, blank=True)
    suggested_amount = models.FloatField(default=0.0)
    duration_days = models.IntegerField(default=7)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'budget_template'

    def __str__(self):
        return self.name


class CleansingLog(models.Model):
    log_id = models.AutoField(primary_key=True)
    action = models.CharField(max_length=50)
    target_type = models.CharField(max_length=50)
    target_id = models.IntegerField()
    description = models.TextField(blank=True)
    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cleansing_log'
        ordering = ['-performed_at']
