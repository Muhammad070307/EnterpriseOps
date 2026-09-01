"""
URL configuration for the EnterpriseOps project.
"""

from django.contrib import admin
from django.urls import include, path

from rest_framework_simplejwt.views import TokenRefreshView

from users.auth_views import LoginView
from users.password_reset_views import (
    ForgotPasswordView,
    ResetPasswordView,
)


urlpatterns = [
    # ---------------------------------------------------------
    # Authentication
    # ---------------------------------------------------------
    path(
        "api/auth/login/",
        LoginView.as_view(),
        name="token_obtain_pair",
    ),

    path(
        "api/auth/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
        ),
    path(
        "api/auth/forgot-password/",
         ForgotPasswordView.as_view(),
        name="forgot_password",
    ),

    path(
        "api/auth/reset-password/<uidb64>/<token>/",
         ResetPasswordView.as_view(),
        name="password_reset_confirm",
    ),

    # ---------------------------------------------------------
    # Django Admin
    # ---------------------------------------------------------
    path(
        "admin/",
        admin.site.urls,
    ),

    # ---------------------------------------------------------
    # EnterpriseOps API
    # ---------------------------------------------------------
    path(
        "api/users/",
        include("users.urls"),
    ),

    path(
        "api/employees/",
        include("employees.urls"),
    ),

    path(
        "api/inventory/",
        include("inventory.urls"),
    ),

    path(
        "api/equipment/",
        include("equipment.urls"),
    ),

    path(
        "api/work-orders/",
        include("work_orders.urls"),
    ),

    path(
        "api/incidents/",
        include("incidents.urls"),
    ),

    path(
        "api/dashboard/",
        include("dashboard.urls"),
    ),
]