from django.contrib import admin

from .models import Equipment


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        "equipment_id",
        "name",
        "category",
        "serial_number",
        "status",
        "assigned_employee",
        "next_maintenance_date",
    )

    list_filter = (
        "category",
        "status",
    )

    search_fields = (
        "equipment_id",
        "name",
        "serial_number",
        "manufacturer",
        "model_number",
        "location",
    )