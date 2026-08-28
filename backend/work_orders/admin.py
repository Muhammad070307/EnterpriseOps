from django.contrib import admin

from .models import WorkOrder


@admin.register(WorkOrder)
class WorkOrderAdmin(admin.ModelAdmin):
    list_display = (
        "work_order_number",
        "title",
        "equipment",
        "assigned_to",
        "priority",
        "status",
        "scheduled_date",
    )

    list_filter = (
        "priority",
        "status",
    )

    search_fields = (
        "work_order_number",
        "title",
        "description",
        "equipment__equipment_id",
        "equipment__name",
        "assigned_to__employee_id",
        "assigned_to__user__username",
    )