"""Shared auth utilities."""
import hashlib
import random
from datetime import timedelta
from django.utils import timezone
from .models import Login, PasswordResetOTP


def hash_password(password):
    """Simple SHA-256 hash with salt."""
    salt = 'tripwallet_salt_2026'
    return hashlib.sha256((salt + password).encode()).hexdigest()


def verify_password(password, hashed):
    return hash_password(password) == hashed


def authenticate_user(username, password, expected_user_type=None):
    try:
        user = Login.objects.get(username=username, is_active=True)
    except Login.DoesNotExist:
        return None
    if expected_user_type and user.user_type != expected_user_type:
        return None
    if not verify_password(password, user.user_password):
        return None
    return user


def login_user(request, user):
    request.session['login_id'] = user.LOGIN_ID
    request.session['user_type'] = user.user_type
    request.session['username'] = user.username


def logout_user(request):
    for key in ('login_id', 'user_type', 'username'):
        if key in request.session:
            del request.session[key]


def generate_otp_for_email(email):
    code = f"{random.randint(0, 999999):06d}"
    otp = PasswordResetOTP.objects.create(
        email=email,
        otp_code=code,
        expires_at=timezone.now() + timedelta(minutes=15),
    )
    return otp


def verify_otp(email, otp_code):
    otp = PasswordResetOTP.objects.filter(email=email, otp_code=otp_code, is_used=False).order_by('-created_at').first()
    if otp and otp.is_valid():
        return otp
    return None
