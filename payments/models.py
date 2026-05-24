import json
import random
import string
from django.db import models
from django.utils import timezone
from accounts.models import Login


def generate_txn_id():
    """Generate unique demo transaction id."""
    while True:
        tid = 'TXN-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        if not Payment.objects.filter(transaction_id=tid).exists():
            return tid


class SubscriptionPlan(models.Model):
    PLAN_CODES = [
        ('FREE', 'Free'),
        ('PRO', 'Pro'),
        ('PREMIUM', 'Premium'),
    ]
    plan_id = models.AutoField(primary_key=True)
    code = models.CharField(max_length=20, unique=True, choices=PLAN_CODES)
    name = models.CharField(max_length=50)
    price_inr = models.FloatField(default=0.0)
    duration_days = models.IntegerField(default=30)
    max_active_trips = models.IntegerField(default=1, help_text="-1 for unlimited")
    max_participants_per_trip = models.IntegerField(default=5, help_text="-1 for unlimited")
    has_ai_assistant = models.BooleanField(default=False)
    has_advanced_analytics = models.BooleanField(default=False)
    has_priority_support = models.BooleanField(default=False)
    has_pdf_export = models.BooleanField(default=False)
    has_csv_export = models.BooleanField(default=True)
    color = models.CharField(max_length=7, default='#003566')
    icon = models.CharField(max_length=10, default='✈️')
    description = models.TextField(blank=True)
    features_json = models.TextField(blank=True, default='[]', help_text="JSON list of feature strings")
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        db_table = 'subscription_plan'
        ordering = ['sort_order', 'price_inr']

    def __str__(self):
        return f"{self.icon} {self.name} (₹{self.price_inr}/mo)"

    def features(self):
        """Return list of feature strings."""
        try:
            return json.loads(self.features_json or '[]')
        except (ValueError, TypeError):
            return []

    @property
    def is_free(self):
        return self.price_inr <= 0


class UserSubscription(models.Model):
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    subscription_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    billing_cycle = models.CharField(max_length=10, choices=BILLING_CYCLES, default='monthly')
    started_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    auto_renew = models.BooleanField(default=False)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'user_subscription'
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.username} → {self.plan.name}"

    def is_expired(self):
        return timezone.now() > self.expires_at

    def days_remaining(self):
        if self.is_expired():
            return 0
        delta = self.expires_at - timezone.now()
        return max(0, delta.days)


class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    METHOD_CHOICES = [
        ('demo_card', 'Demo Card'),
        ('demo_upi', 'Demo UPI'),
        ('demo_netbanking', 'Demo Net Banking'),
    ]
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    payment_id = models.AutoField(primary_key=True)
    subscription = models.ForeignKey(UserSubscription, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    user = models.ForeignKey(Login, on_delete=models.CASCADE, related_name='payments')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    billing_cycle = models.CharField(max_length=10, choices=BILLING_CYCLES, default='monthly')
    amount = models.FloatField()
    currency = models.CharField(max_length=5, default='INR')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=30, unique=True)
    payment_method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='demo_card')
    card_last4 = models.CharField(max_length=4, blank=True)
    card_holder = models.CharField(max_length=100, blank=True)
    upi_id = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    is_demo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'payment'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_id} - ₹{self.amount} ({self.status})"

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = generate_txn_id()
        super().save(*args, **kwargs)
