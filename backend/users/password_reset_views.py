from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User


class ForgotPasswordView(APIView):
    """
    Sends a password-reset link to the user's email address.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()

        if not email:
            return Response(
                {"detail": "Email address is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            # Don't reveal whether an email exists.
            return Response(
                {
                    "detail": (
                        "If an account exists with this email, "
                        "a password reset link has been sent."
                    )
                },
                status=status.HTTP_200_OK,
            )

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        reset_path = reverse(
            "password_reset_confirm",
            kwargs={
                "uidb64": uid,
                "token": token,
            },
        )

        # Development frontend URL
        reset_url = (
           f"http://localhost:5173/reset-password/{uid}/{token}/"
        )

        send_mail(
            subject="EnterpriseOps Password Reset",
            message=(
                f"Hello {user.first_name or user.username},\n\n"
                "You requested a password reset for your EnterpriseOps "
                "account.\n\n"
                f"Reset your password using this link:\n{reset_url}\n\n"
                "If you did not request this, you can safely ignore "
                "this email.\n\n"
                "EnterpriseOps"
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return Response(
            {
                "detail": (
                    "If an account exists with this email, "
                    "a password reset link has been sent."
                )
            },
            status=status.HTTP_200_OK,
        )


class ResetPasswordView(APIView):
    """
    Resets the user's password using a valid UID and token.
    """

    permission_classes = [AllowAny]

    def post(self, request, uidb64, token):
        from django.contrib.auth import get_user_model
        from django.utils.http import urlsafe_base64_decode

        password = request.data.get("password", "")
        password_confirm = request.data.get("password_confirm", "")

        if not password or not password_confirm:
            return Response(
                {
                    "detail": (
                        "Password and password confirmation are required."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if password != password_confirm:
            return Response(
                {"detail": "Passwords do not match."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(password) < 8:
            return Response(
                {
                    "detail": (
                        "Password must be at least 8 characters long."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        UserModel = get_user_model()

        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = UserModel.objects.get(pk=uid)
        except (
            TypeError,
            ValueError,
            OverflowError,
            UserModel.DoesNotExist,
        ):
            user = None

        if user is None:
            return Response(
                {"detail": "Invalid or expired password reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not default_token_generator.check_token(user, token):
            return Response(
                {"detail": "Invalid or expired password reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(password)
        user.save(update_fields=["password"])

        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )