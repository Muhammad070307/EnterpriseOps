from django.db import models
from employees.models import Employee


class Equipment(models.Model):
    class EquipmentStatus(models.TextChoices):
        OPERATIONAL = "OPERATIONAL", "Operational"
        UNDER_MAINTENANCE = "UNDER_MAINTENANCE", "Under Maintenance"
        OUT_OF_SERVICE = "OUT_OF_SERVICE", "Out of Service"
        RETIRED = "RETIRED", "Retired"

    equipment_id = models.CharField(
        max_length=30,
        unique=True,
    )
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    serial_number = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
    )
    manufacturer = models.CharField(max_length=100, blank=True)
    model_number = models.CharField(max_length=100, blank=True)

    location = models.CharField(max_length=150, blank=True)

    purchase_date = models.DateField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=30,
        choices=EquipmentStatus.choices,
        default=EquipmentStatus.OPERATIONAL,
    )

    assigned_employee = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_equipment",
    )

    last_maintenance_date = models.DateField(
        null=True,
        blank=True,
    )
    next_maintenance_date = models.DateField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.equipment_id} - {self.name}"