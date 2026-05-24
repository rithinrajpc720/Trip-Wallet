from django import forms
from .models import Trip


class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = ['trip_name', 'destination', 'start_date', 'end_date', 'base_currency', 'total_budget', 'description', 'status']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }


class JoinTripForm(forms.Form):
    join_code = forms.CharField(max_length=6, min_length=6)

    def clean_join_code(self):
        code = self.cleaned_data['join_code'].upper()
        if not Trip.objects.filter(join_code=code).exists():
            raise forms.ValidationError('Invalid join code.')
        return code
