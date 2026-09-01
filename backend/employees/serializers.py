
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
        Validate username and email uniqueness.

        During an update, the current employee's existing
        username/email are allowed to remain unchanged.
        """

        user_data = attrs.get("user", {})

        username = user_data.get("username")
        email = user_data.get("email")

        current_user = None

        if self.instance is not None:
            current_user = self.instance.user

        # ---------------------------------------------------------
        # Username uniqueness
        # ---------------------------------------------------------
        if username:
            existing_user = User.objects.filter(
                username=username
            ).first()

            if existing_user and existing_user != current_user:
                raise serializers.ValidationError({
                    "username": "This username is already in use."
                })

        # ---------------------------------------------------------
        # Email uniqueness
        # ---------------------------------------------------------
        if email:
            existing_user = User.objects.filter(
                email__iexact=email
            ).first()

            if existing_user and existing_user != current_user:
                raise serializers.ValidationError({
                    "email": "This email address is already in use."
                })

        # ---------------------------------------------------------
        # Employee ID uniqueness
        # ---------------------------------------------------------
        employee_id = attrs.get("employee_id")

        if employee_id:
            existing_employee = Employee.objects.filter(
                employee_id=employee_id
            ).first()

            if (
                existing_employee
                and existing_employee != self.instance
            ):
                raise serializers.ValidationError({
                    "employee_id": "This employee ID is already in use."
                })

        return attrs

    def create(self, validated_data):
        """
        Create the User and Employee together.
        """

        user_data = validated_data.pop("user", {})
        password = validated_data.pop("password", None)

        username = user_data.get("username")
        email = user_data.get("email")

        # ---------------------------------------------------------
        # Required username
        # ---------------------------------------------------------
        if not username:
            raise serializers.ValidationError({
                "username": "Username is required."
            })

        # ---------------------------------------------------------
        # Required email
        # ---------------------------------------------------------
        if not email:
            raise serializers.ValidationError({
                "email": "Email is required."
            })

        # ---------------------------------------------------------
        # Required password
        # ---------------------------------------------------------
        if not password:
            raise serializers.ValidationError({
                "password": "Password is required when creating an employee."
            })

        # ---------------------------------------------------------
        # Final duplicate protection
        #
        # This protects against a race condition where another
        # request creates the same username/email after validate()
        # but before create_user().
        # ---------------------------------------------------------
        if User.objects.filter(username=username).exists():
            raise serializers.ValidationError({
                "username": "This username is already in use."
            })

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError({
                "email": "This email address is already in use."
            })

        # ---------------------------------------------------------
        # Create User
        # ---------------------------------------------------------
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=user_data.get("first_name", ""),
            last_name=user_data.get("last_name", ""),
        )

        # ---------------------------------------------------------
        # Create Employee
        # ---------------------------------------------------------
        employee = Employee.objects.create(
            user=user,
            **validated_data,
        )

        return employee

    def update(self, instance, validated_data):
        """
        Update both the Employee and its related User.
        """

        user_data = validated_data.pop("user", {})
        password = validated_data.pop("password", None)

        user = instance.user

        # ---------------------------------------------------------
        # Username
        # ---------------------------------------------------------
        if "username" in user_data:
            user.username = user_data["username"]

        # ---------------------------------------------------------
        # Email
        # ---------------------------------------------------------
        if "email" in user_data:
            user.email = user_data["email"]

        # ---------------------------------------------------------
        # First name
        # ---------------------------------------------------------
        if "first_name" in user_data:
            user.first_name = user_data["first_name"]

        # ---------------------------------------------------------
        # Last name
        # ---------------------------------------------------------
        if "last_name" in user_data:
            user.last_name = user_data["last_name"]

        # ---------------------------------------------------------
        # Password
        # ---------------------------------------------------------
        if password:
            user.set_password(password)

        user.save()

        # ---------------------------------------------------------
        # Employee fields
        # ---------------------------------------------------------
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        return instance
