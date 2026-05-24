from django import forms
from .models import Login


class TravelerRegisterForm(forms.Form):
    full_name = forms.CharField(max_length=100)
    username = forms.CharField(max_length=50)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, min_length=6)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    phone = forms.CharField(max_length=15)
    home_city = forms.CharField(max_length=100, required=False)
    preferred_currency = forms.CharField(max_length=5, initial='INR')

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        if Login.objects.filter(username=cleaned.get('username')).exists():
            raise forms.ValidationError('Username already taken.')
        if Login.objects.filter(email=cleaned.get('email')).exists():
            raise forms.ValidationError('Email already registered.')
        return cleaned


class CoordinatorRegisterForm(forms.Form):
    full_name = forms.CharField(max_length=100)
    username = forms.CharField(max_length=50)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, min_length=6)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    phone = forms.CharField(max_length=15)
    organization_name = forms.CharField(max_length=100, required=False)
    experience_years = forms.IntegerField(min_value=0, initial=0)
    preferred_currency = forms.CharField(max_length=5, initial='INR')

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        if Login.objects.filter(username=cleaned.get('username')).exists():
            raise forms.ValidationError('Username already taken.')
        if Login.objects.filter(email=cleaned.get('email')).exists():
            raise forms.ValidationError('Email already registered.')
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(max_length=50)
    password = forms.CharField(widget=forms.PasswordInput)


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField()


class OTPVerifyForm(forms.Form):
    email = forms.EmailField(widget=forms.HiddenInput)
    otp_code = forms.CharField(max_length=6, min_length=6)


class ResetPasswordForm(forms.Form):
    email = forms.EmailField(widget=forms.HiddenInput)
    new_password = forms.CharField(widget=forms.PasswordInput, min_length=6)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('new_password') != cleaned.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return cleaned
