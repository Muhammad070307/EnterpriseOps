from django.utils import timezone
from rest_framework import serializers

from .models import Incident


class IncidentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = "__all__"
        read_only_fields = (
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        status = attrs.get(
            "status",
            getattr(self.instance, "status", Incident.Status.REPORTED),
        )

        is_resolved = attrs.get(
            "is_resolved",
            getattr(self.instance, "is_resolved", False),
        )

        resolved_at = attrs.get(
            "resolved_at",
            getattr(self.instance, "resolved_at", None),
        )

        # A resolved incident must have a resolution timestamp.
        if is_resolved and resolved_at is None:
            attrs["resolved_at"] = timezone.now()

        # A non-resolved incident should not have a resolution timestamp.
        if not is_resolved and resolved_at is not None:
            raise serializers.ValidationError(
                {
                    "resolved_at": (
                        "An incident that is not resolved "
                        "cannot have a resolved_at timestamp."
                    )
                }
            )

        # A resolved incident should have RESOLVED or CLOSED status.
        if is_resolved and status not in (
            Incident.Status.RESOLVED,
            Incident.Status.CLOSED,
        ):
            raise serializers.ValidationError(
                {
                    "status": (
                        "A resolved incident must have a status of "
                        "RESOLVED or CLOSED."
                    )
                }
            )

        return attrs