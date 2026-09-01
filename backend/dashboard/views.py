from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from employees.models import Employee
from equipment.models import Equipment
from incidents.models import Incident
from work_orders.models import WorkOrder


class AdminDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Only administrators can access the admin dashboard.
        if request.user.role != "ADMIN":
            return Response(
                {
                    "detail": "You do not have permission to access the admin dashboard."
                },
                status=403,
            )

        return Response(
            {
                "total_employees": Employee.objects.count(),
                "work_orders": WorkOrder.objects.count(),
                "open_incidents": Incident.objects.filter(
                    status__in=[
                        Incident.Status.REPORTED,
                        Incident.Status.INVESTIGATING,
                    ]
                ).count(),
                "equipment": Equipment.objects.count(),
            }
        )