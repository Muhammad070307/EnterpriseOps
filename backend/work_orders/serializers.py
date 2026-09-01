from rest_framework import serializers

from .models import WorkOrder


class WorkOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkOrder
        fields = "__all__"
        read_only_fields = [
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        request = self.context.get("request")

        # --------------------------------------------------------
        # AUTHENTICATION
        # --------------------------------------------------------
        if not request or not request.user.is_authenticated:
            return attrs

        user = request.user
        role = user.role

        # --------------------------------------------------------
        # TECHNICIAN FIELD-LEVEL ACCESS
        # --------------------------------------------------------
        if role == "TECHNICIAN":
            allowed_fields = {
                "status",
                "started_at",
                "completed_at",
                "notes",
            }

            unauthorized = set(attrs.keys()) - allowed_fields

            if unauthorized:
                errors = {
                    field: (
                        f"Technicians are not allowed to modify "
                        f"{field.replace('_', ' ')}."
                    )
                    for field in unauthorized
                }

                raise serializers.ValidationError(errors)

        # --------------------------------------------------------
        # SUPERVISOR FIELD-LEVEL ACCESS
        # --------------------------------------------------------
        elif role == "SUPERVISOR":
            protected_fields = {
                "work_order_number",
                "equipment",
            }

            attempted = protected_fields.intersection(attrs.keys())

            if attempted:
                errors = {
                    field: (
                        f"Supervisors are not allowed to modify "
                        f"{field.replace('_', ' ')}."
                    )
                    for field in attempted
                }

                raise serializers.ValidationError(errors)

        # --------------------------------------------------------
        # MANAGER FIELD-LEVEL ACCESS
        # --------------------------------------------------------
        elif role == "MANAGER":
            if "work_order_number" in attrs:
                raise serializers.ValidationError({
                    "work_order_number": (
                        "Managers are not allowed to modify "
                        "the work order number."
                    )
                })

        # --------------------------------------------------------
        # STATUS / TIMESTAMP BUSINESS RULES
        # --------------------------------------------------------
        instance = getattr(self, "instance", None)

        status_value = attrs.get(
            "status",
            instance.status if instance else None,
        )

        started_at = attrs.get(
            "started_at",
            instance.started_at if instance else None,
        )

        completed_at = attrs.get(
            "completed_at",
            instance.completed_at if instance else None,
        )

        errors = {}

        # IN_PROGRESS requires started_at
        if (
            status_value == WorkOrder.Status.IN_PROGRESS
            and started_at is None
        ):
            errors["started_at"] = (
                "A work order must have a start time "
                "when its status is In Progress."
            )

        # COMPLETED requires completed_at
        if (
            status_value == WorkOrder.Status.COMPLETED
            and completed_at is None
        ):
            errors["completed_at"] = (
                "A completed work order must have a "
                "completion time."
            )

        # OPEN cannot have completed_at
        if (
            status_value == WorkOrder.Status.OPEN
            and completed_at is not None
        ):
            errors["completed_at"] = (
                "An open work order cannot have "
                "a completion time."
            )

        # Completion cannot occur before start
        if (
            started_at is not None
            and completed_at is not None
            and completed_at < started_at
        ):
            errors["completed_at"] = (
                "Completion time cannot be earlier "
                "than start time."
            )

        if errors:
            raise serializers.ValidationError(errors)

        return attrs