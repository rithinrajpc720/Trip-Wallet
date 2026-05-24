from django.db import models
from accounts.models import Login
from trips.models import Trip


class Settlement(models.Model):
    settlement_id = models.AutoField(primary_key=True)
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='settlements')
    payer = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='payments_made')
    payee = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='payments_received')
    amount = models.FloatField()
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'settlement'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.payer.username} → {self.payee.username}: {self.amount}"


class SettlementPayment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    settlement = models.ForeignKey(Settlement, on_delete=models.CASCADE, related_name='payments')
    amount = models.FloatField()
    method = models.CharField(max_length=50, default='Cash')
    reference = models.CharField(max_length=100, blank=True)
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'settlement_payment'
