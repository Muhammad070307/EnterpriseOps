from django.contrib import admin

from .models import Incident


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = (
        "incident_number",
        "title",
        "severity",
        "status",
        "incident_type",
        "reported_by",
        "equipment",
        "occurred_at",
        "is_resolved",
    )

    list_filter = (
        "severity",
        "status",
        "incident_type",
        "is_resolved",
    )

    search_fields = (
        "incident_number",
        "title",
        "description",
        "incident_type",
        "reported_by__employee_id",
        "reported_by__user__username",
        "equipment__equipment_id",
        "equipment__name",
    )