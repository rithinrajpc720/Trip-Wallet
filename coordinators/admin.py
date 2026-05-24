from django.contrib import admin
from .models import Coordinator


@admin.register(Coordinator)
class CoordinatorAdmin(admin.ModelAdmin):
    list_display = ('coordinator_id', 'full_name', 'phone', 'organization_name', 'preferred_currency')
    search_fields = ('full_name', 'organization_name')
