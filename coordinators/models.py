from django.db import models
from accounts.models import Login


class Coordinator(models.Model):
    coordinator_id = models.AutoField(primary_key=True)
    login = models.OneToOneField(Login, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    organization_name = models.CharField(max_length=100, blank=True)
    experience_years = models.IntegerField(default=0)
    preferred_currency = models.CharField(max_length=5, default='INR')

    class Meta:
        db_table = 'coordinator'

    def __str__(self):
        return self.full_name
