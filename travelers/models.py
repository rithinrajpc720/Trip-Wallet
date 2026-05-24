from django.db import models
from accounts.models import Login


class Traveler(models.Model):
    traveler_id = models.AutoField(primary_key=True)
    login = models.OneToOneField(Login, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    home_city = models.CharField(max_length=100, blank=True)
    preferred_currency = models.CharField(max_length=5, default='INR')

    class Meta:
        db_table = 'traveler'

    def __str__(self):
        return self.full_name
