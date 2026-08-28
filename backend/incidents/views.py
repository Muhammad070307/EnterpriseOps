from rest_framework import permissions, viewsets

from .models import Incident
from .serializers import IncidentSerializer


class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.select_related(
        "reported_by",
        "equipment",
    ).all()

    serializer_class = IncidentSerializer
    permission_classes = [permissions.IsAuthenticated]