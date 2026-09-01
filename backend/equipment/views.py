from rest_framework import viewsets

from .models import Equipment
from .serializers import EquipmentSerializer
from users.permissions import IsOperationalUser


class EquipmentViewSet(viewsets.ModelViewSet):
    queryset = Equipment.objects.select_related(
        "assigned_employee",
        "assigned_employee__user",
    ).all()

    serializer_class = EquipmentSerializer
    permission_classes = [IsOperationalUser]