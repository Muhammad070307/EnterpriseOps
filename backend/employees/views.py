
from rest_framework import viewsets

from .models import Employee
from .serializers import EmployeeSerializer
from users.permissions import IsSupervisor


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related(
        "user",
        "supervisor",
    ).all()

    serializer_class = EmployeeSerializer
    permission_classes = [IsSupervisor]

