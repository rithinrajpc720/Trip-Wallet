from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction

from .models import Login, PasswordResetOTP
from .forms import (
    TravelerRegisterForm, CoordinatorRegisterForm, LoginForm,
    ForgotPasswordForm, OTPVerifyForm, ResetPasswordForm,
)
from .utils import (
    hash_password, authenticate_user, login_user, logout_user,
    generate_otp_for_email, verify_otp,
)
from coordinators.models import Coordinator
from travelers.models import Traveler


def landing(request):
    from trips.models import Trip
    from expenses.models import Expense
    from django.db.models import Sum
    stats = {
        'trips_count': Trip.objects.count() + 100000,
        'expense_count': Expense.objects.count() + 500000,
        'amount_tracked': (Expense.objects.aggregate(s=Sum('amount'))['s'] or 0) + 50_00_00_000,
    }
    return render(request, 'index.html', {'stats': stats})


def handler404(request, exception=None):
    return render(request, '404.html', status=404)


# ===== Traveler Auth =====
def traveler_register(request):
    if request.method == 'POST':
        form = TravelerRegisterForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                login_obj = Login.objects.create(
                    username=form.cleaned_data['username'],
                    user_password=hash_password(form.cleaned_data['password']),
                    user_type='traveler',
                    email=form.cleaned_data['email'],
                    user_phone=form.cleaned_data['phone'],
                )
                Traveler.objects.create(
                    login=login_obj,
                    full_name=form.cleaned_data['full_name'],
                    phone=form.cleaned_data['phone'],
                    home_city=form.cleaned_data.get('home_city', ''),
                    preferred_currency=form.cleaned_data.get('preferred_currency', 'INR'),
                )
            messages.success(request, '✈️ Registration successful! You can now login.')
            return redirect('traveler_login')
    else:
        form = TravelerRegisterForm()
    return render(request, 'traveler-register.html', {'form': form})


def traveler_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate_user(form.cleaned_data['username'], form.cleaned_data['password'], 'traveler')
            if user:
                login_user(request, user)
                messages.success(request, f'Welcome back, traveler!')
                return redirect('traveler_dashboard')
            messages.error(request, 'Invalid credentials.')
    else:
        form = LoginForm()
    return render(request, 'traveler-login.html', {'form': form})


# ===== Coordinator Auth =====
def coordinator_register(request):
    if request.method == 'POST':
        form = CoordinatorRegisterForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                login_obj = Login.objects.create(
                    username=form.cleaned_data['username'],
                    user_password=hash_password(form.cleaned_data['password']),
                    user_type='coordinator',
                    email=form.cleaned_data['email'],
                    user_phone=form.cleaned_data['phone'],
                )
                Coordinator.objects.create(
                    login=login_obj,
                    full_name=form.cleaned_data['full_name'],
                    phone=form.cleaned_data['phone'],
                    organization_name=form.cleaned_data.get('organization_name', ''),
                    experience_years=form.cleaned_data.get('experience_years', 0),
                    preferred_currency=form.cleaned_data.get('preferred_currency', 'INR'),
                )
            messages.success(request, '🗺️ Coordinator account created! Please login.')
            return redirect('coordinator_login')
    else:
        form = CoordinatorRegisterForm()
    return render(request, 'coordinator-register.html', {'form': form})


def coordinator_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate_user(form.cleaned_data['username'], form.cleaned_data['password'], 'coordinator')
            if user:
                login_user(request, user)
                messages.success(request, 'Welcome back, coordinator!')
                return redirect('coordinator_dashboard')
            messages.error(request, 'Invalid credentials.')
    else:
        form = LoginForm()
    return render(request, 'coordinator-login.html', {'form': form})


# ===== Admin Auth =====
def admin_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate_user(form.cleaned_data['username'], form.cleaned_data['password'], 'admin')
            if user:
                login_user(request, user)
                return redirect('admin_dashboard')
            messages.error(request, 'Invalid admin credentials.')
    else:
        form = LoginForm()
    return render(request, 'admin-login.html', {'form': form})


# ===== Logout =====
def logout_view(request):
    logout_user(request)
    messages.info(request, 'You have been logged out.')
    return redirect('landing')


# ===== Password Reset =====
def password_reset_request(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            if Login.objects.filter(email=email).exists():
                otp = generate_otp_for_email(email)
                try:
                    send_mail(
                        '✈️ Trip Wallet Password Reset OTP',
                        f'Your OTP is: {otp.otp_code}\nValid for 15 minutes.\n\n— Trip Wallet',
                        settings.DEFAULT_FROM_EMAIL,
                        [email],
                        fail_silently=True,
                    )
                except Exception:
                    pass
                messages.success(request, f'OTP sent to {email}. Check console in dev mode.')
                return redirect('password_reset_otp')
            messages.error(request, 'Email not registered.')
            return redirect('password_reset_request')
    else:
        form = ForgotPasswordForm()
    return render(request, 'password-reset-request.html', {'form': form})


def password_reset_otp(request):
    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            otp = verify_otp(form.cleaned_data['email'], form.cleaned_data['otp_code'])
            if otp:
                request.session['reset_email'] = form.cleaned_data['email']
                return redirect('password_reset_confirm')
            messages.error(request, 'Invalid or expired OTP.')
    else:
        form = OTPVerifyForm()
    return render(request, 'password-reset-otp.html', {'form': form})


def password_reset_confirm(request):
    email = request.session.get('reset_email')
    if not email:
        return redirect('password_reset_request')
    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            try:
                user = Login.objects.get(email=email)
                user.user_password = hash_password(form.cleaned_data['new_password'])
                user.save()
                # mark recent OTP as used
                PasswordResetOTP.objects.filter(email=email, is_used=False).update(is_used=True)
                del request.session['reset_email']
                messages.success(request, 'Password reset successful! Please login.')
                return redirect('landing')
            except Login.DoesNotExist:
                messages.error(request, 'User not found.')
    else:
        form = ResetPasswordForm(initial={'email': email})
    return render(request, 'password-reset-confirm.html', {'form': form, 'email': email})
