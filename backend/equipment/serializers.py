from rest_framework import serializers

from .models import Equipment
from employees.models import Employee


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = "__all__"

    def validate_assigned_employee(self, value):
        if value is not None and value.employment_status == Employee.EmploymentStatus.TERMINATED:
            raise serializers.ValidationError(
                "A terminated employee cannot be assigned equipment."
            )

        return value