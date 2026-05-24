from django.db import models
from django.utils import timezone


class Login(models.Model):
    USER_TYPES = [
        ('admin', 'Admin'),
        ('coordinator', 'Coordinator'),
        ('traveler', 'Traveler'),
    ]
    LOGIN_ID = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50, unique=True)
    user_password = models.CharField(max_length=255)
    user_type = models.CharField(max_length=15, choices=USER_TYPES)
    email = models.EmailField(unique=True)
    user_phone = models.CharField(max_length=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'login'

    def __str__(self):
        return f"{self.username} ({self.user_type})"

    def get_display_name(self):
        if self.user_type == 'coordinator':
            try:
                return self.coordinator.full_name
            except Exception:
                return self.username
        if self.user_type == 'traveler':
            try:
                return self.traveler.full_name
            except Exception:
                return self.username
        return self.username


class PasswordResetOTP(models.Model):
    otp_id = models.AutoField(primary_key=True)
    email = models.EmailField()
    otp_code = models.CharField(max_length=6)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = 'password_reset_otp'
        ordering = ['-created_at']

    def is_valid(self):
        return (not self.is_used) and timezone.now() < self.expires_at
