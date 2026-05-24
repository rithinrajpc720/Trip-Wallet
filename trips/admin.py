from django.contrib import admin
from .models import Trip, TripParticipant


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('trip_id', 'trip_name', 'destination', 'coordinator', 'total_budget', 'status', 'join_code')
    list_filter = ('status',)
    search_fields = ('trip_name', 'destination', 'join_code')


@admin.register(TripParticipant)
class TripParticipantAdmin(admin.ModelAdmin):
    list_display = ('participant_id', 'trip', 'traveler', 'is_active', 'joined_at')
    list_filter = ('is_active',)
