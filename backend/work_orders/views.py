from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from .models import WorkOrder
from .serializers import WorkOrderSerializer


class WorkOrderViewSet(viewsets.ModelViewSet):
    serializer_class = WorkOrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        queryset = WorkOrder.objects.select_related(
            "equipment",
            "assigned_to",
            "assigned_to__user",
        )

        # --------------------------------------------------------
        # ADMIN
        # --------------------------------------------------------
        if user.role == "ADMIN":
            return queryset

        # --------------------------------------------------------
        # MANAGER
        # --------------------------------------------------------
        if user.role == "MANAGER":
            return queryset

        # --------------------------------------------------------
        # SUPERVISOR
        # --------------------------------------------------------
        if user.role == "SUPERVISOR":
            return queryset

        # --------------------------------------------------------
        # TECHNICIAN
        # --------------------------------------------------------
        if user.role == "TECHNICIAN":
            employee = getattr(
                user,
                "employee_profile",
                None,
            )

            if employee is None:
                return queryset.none()

            return queryset.filter(
                assigned_to=employee
            )

        # Unknown roles receive nothing.
        return queryset.none()

    def create(self, request, *args, **kwargs):
        """
        Technicians are not allowed to create work orders.

        This check happens before serializer validation so that
        unauthorized technicians receive HTTP 403 instead of
        potentially receiving HTTP 400 from serializer validation.
        """
        if request.user.role == "TECHNICIAN":
            raise PermissionDenied(
                "Technicians cannot create work orders."
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        user = self.request.user

        # --------------------------------------------------------
        # TECHNICIAN
        # --------------------------------------------------------
        if user.role == "TECHNICIAN":
            employee = getattr(
                user,
                "employee_profile",
                None,
            )

            if employee is None:
                raise PermissionDenied(
                    "Technician employee profile not found."
                )

            instance = self.get_object()

            # Defense-in-depth object-level protection.
            if instance.assigned_to != employee:
                raise PermissionDenied(
                    "You can only update work orders assigned to you."
                )

            serializer.save()
            return

        # --------------------------------------------------------
        # SUPERVISOR / MANAGER / ADMIN
        # --------------------------------------------------------
        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user

        # Only ADMIN can delete work orders.
        if user.role != "ADMIN":
            raise PermissionDenied(
                "Only administrators can delete work orders."
            )

        instance.delete()