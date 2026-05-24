from django import forms
from .models import Coordinator


class CoordinatorProfileForm(forms.ModelForm):
    class Meta:
        model = Coordinator
        fields = ['full_name', 'phone', 'organization_name', 'experience_years', 'preferred_currency']
