import re
from django import forms


class CardPaymentForm(forms.Form):
    """Demo card payment form. NOT a real payment processor."""
    card_holder = forms.CharField(max_length=100, label="Cardholder Name")
    card_number = forms.CharField(
        max_length=19,
        min_length=13,
        label="Card Number",
        widget=forms.TextInput(attrs={'placeholder': '4111 1111 1111 1111', 'autocomplete': 'off'}),
    )
    expiry = forms.CharField(
        max_length=5,
        label="Expiry (MM/YY)",
        widget=forms.TextInput(attrs={'placeholder': 'MM/YY', 'autocomplete': 'off'}),
    )
    cvv = forms.CharField(
        max_length=4,
        min_length=3,
        label="CVV",
        widget=forms.PasswordInput(attrs={'placeholder': '123', 'autocomplete': 'off'}),
    )

    def clean_card_number(self):
        raw = re.sub(r'\s+', '', self.cleaned_data['card_number'])
        if not raw.isdigit():
            raise forms.ValidationError('Card number must contain only digits.')
        if len(raw) < 13 or len(raw) > 19:
            raise forms.ValidationError('Card number must be 13-19 digits.')
        return raw

    def clean_expiry(self):
        val = self.cleaned_data['expiry'].strip()
        if not re.match(r'^\d{2}/\d{2}$', val):
            raise forms.ValidationError('Format: MM/YY')
        mm, yy = val.split('/')
        if not (1 <= int(mm) <= 12):
            raise forms.ValidationError('Invalid month.')
        return val

    def clean_cvv(self):
        cvv = self.cleaned_data['cvv'].strip()
        if not cvv.isdigit():
            raise forms.ValidationError('CVV must be digits.')
        return cvv

    def card_last4(self):
        if self.is_valid():
            num = self.cleaned_data.get('card_number', '')
            return num[-4:] if len(num) >= 4 else ''
        return ''


class UpiPaymentForm(forms.Form):
    """Demo UPI payment form."""
    upi_id = forms.CharField(
        max_length=100,
        label="UPI ID",
        widget=forms.TextInput(attrs={'placeholder': 'yourname@bank'}),
    )

    def clean_upi_id(self):
        val = self.cleaned_data['upi_id'].strip().lower()
        if '@' not in val or len(val) < 5:
            raise forms.ValidationError('Invalid UPI ID format (e.g. yourname@bank).')
        return val


class SubscriptionPlanForm(forms.ModelForm):
    """Admin form to manage plans."""
    from .models import SubscriptionPlan

    class Meta:
        from .models import SubscriptionPlan
        model = SubscriptionPlan
        fields = [
            'code', 'name', 'price_inr', 'duration_days',
            'max_active_trips', 'max_participants_per_trip',
            'has_ai_assistant', 'has_advanced_analytics',
            'has_priority_support', 'has_pdf_export', 'has_csv_export',
            'color', 'icon', 'description', 'features_json', 'is_active', 'sort_order',
        ]
