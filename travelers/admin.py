from django.contrib import admin
from .models import Traveler


@admin.register(Traveler)
class TravelerAdmin(admin.ModelAdmin):
    list_display = ('traveler_id', 'full_name', 'phone', 'home_city', 'preferred_currency')
    search_fields = ('full_name', 'home_city')
