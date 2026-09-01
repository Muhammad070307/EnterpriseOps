from rest_framework import viewsets

from .models import InventoryItem
from .serializers import InventoryItemSerializer
from users.permissions import IsOperationalUser


class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer
    permission_classes = [IsOperationalUser]