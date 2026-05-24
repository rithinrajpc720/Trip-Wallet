import random
import string
from django.db import models
from coordinators.models import Coordinator
from travelers.models import Traveler


def generate_join_code():
    while True:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if not Trip.objects.filter(join_code=code).exists():
            return code


class Trip(models.Model):
    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
    ]
    trip_id = models.AutoField(primary_key=True)
    coordinator = models.ForeignKey(Coordinator, on_delete=models.CASCADE, related_name='trips')
    trip_name = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    base_currency = models.CharField(max_length=5, default='INR')
    total_budget = models.FloatField()
    description = models.TextField(blank=True)
    join_code = models.CharField(max_length=6, unique=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='planning')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'trip'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.join_code:
            self.join_code = generate_join_code()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.trip_name

    def get_total_spent(self):
        from expenses.models import Expense
        from django.db.models import Sum
        result = Expense.objects.filter(trip=self).aggregate(total=Sum('amount'))
        return result['total'] or 0.0

    def get_budget_used_percent(self):
        if self.total_budget == 0:
            return 0
        return min(100, (self.get_total_spent() / self.total_budget) * 100)

    def get_active_participants(self):
        return self.tripparticipant_set.filter(is_active=True)


class TripParticipant(models.Model):
    participant_id = models.AutoField(primary_key=True)
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE)
    traveler = models.ForeignKey(Traveler, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'trip_participant'
        unique_together = ('trip', 'traveler')

    def __str__(self):
        return f"{self.traveler.full_name} in {self.trip.trip_name}"
