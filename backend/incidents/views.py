from django.db.models import Q
from rest_framework import viewsets

from .models import Incident
from .serializers import IncidentSerializer
from users.permissions import IsOperationalUser


class IncidentViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentSerializer
    permission_classes = [IsOperationalUser]

    def get_queryset(self):
        user = self.request.user

        queryset = Incident.objects.select_related(
            "reported_by",
            "reported_by__user",
            "equipment",
            "equipment__assigned_employee",
            "equipment__assigned_employee__user",
        )

        # ADMIN and MANAGER can see all incidents.
        if user.role in ["ADMIN", "MANAGER"]:
            return queryset.all()

        # SUPERVISOR can see incidents reported by
        # themselves or their direct subordinates.
        if user.role == "SUPERVISOR":
            try:
                employee = user.employee_profile
            except Exception:
                return queryset.none()

            return queryset.filter(
                Q(reported_by=employee)
                | Q(reported_by__supervisor=employee)
            ).distinct()

        # TECHNICIAN can see incidents that:
        # 1. They reported themselves, OR
        # 2. Involve equipment assigned to them.
        if user.role == "TECHNICIAN":
            try:
                employee = user.employee_profile
            except Exception:
                return queryset.none()

            return queryset.filter(
                Q(reported_by=employee)
                | Q(equipment__assigned_employee=employee)
            ).distinct()

        # Unknown roles receive no incidents.
        return queryset.none()