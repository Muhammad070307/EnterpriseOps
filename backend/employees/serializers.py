from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Employee


User = get_user_model()


class EmployeeSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source="user.username",
        required=True,
    )

    email = serializers.EmailField(
        source="user.email",
        required=True,
    )

    first_name = serializers.CharField(
        source="user.first_name",
        required=False,
        allow_blank=True,
    )

    last_name = serializers.CharField(
        source="user.last_name",
        required=False,
        allow_blank=True,
    )

    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=False,
    )

    class Meta:
        model = Employee

        fields = [
            "id",
            "employee_id",
            "department",
            "job_title",
            "phone",
            "date_joined",
            "employment_status",
            "supervisor",
            "created_at",
            "updated_at",
            "user",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "user",
        ]

    def validate(self, attrs):
        """
        Validate username uniqueness while allowing the employee
        to keep their existing username during an update.
        """

        user_data = attrs.get("user", {})
        username = user_data.get("username")

        if username:
            existing_user = User.objects.filter(
                username=username
            ).first()

            if existing_user:
                # During update, allow the current user's username.
                if self.instance is None or existing_user != self.instance.user:
                    raise serializers.ValidationError({
                        "username": "This username is already in use."
                    })

        return attrs

    def create(self, validated_data):
        user_data = validated_data.pop("user", {})
        password = validated_data.pop("password", None)

        username = user_data.get("username")

        if not username:
            raise serializers.ValidationError({
                "username": "Username is required."
            })

        if not password:
            raise serializers.ValidationError({
                "password": "Password is required when creating an employee."
            })

        user = User.objects.create_user(
            username=username,
            email=user_data.get("email", ""),
            password=password,
            first_name=user_data.get("first_name", ""),
            last_name=user_data.get("last_name", ""),
        )

        employee = Employee.objects.create(
            user=user,
            **validated_data,
        )

        return employee

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        password = validated_data.pop("password", None)

        user = instance.user

        # Update username
        if "username" in user_data:
            user.username = user_data["username"]

        # Update email
        if "email" in user_data:
            user.email = user_data["email"]

        # Update first name
        if "first_name" in user_data:
            user.first_name = user_data["first_name"]

        # Update last name
        if "last_name" in user_data:
            user.last_name = user_data["last_name"]

        # Update password only if supplied
        if password:
            user.set_password(password)

        user.save()

        # Update Employee fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        return instance