from django import forms
from .models import Traveler


class TravelerProfileForm(forms.ModelForm):
    class Meta:
        model = Traveler
        fields = ['full_name', 'phone', 'home_city', 'preferred_currency']
