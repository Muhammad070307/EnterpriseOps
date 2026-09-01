from rest_framework.permissions import BasePermission


class RolePermission(BasePermission):
    """
    Base permission class for role-based access control.
    """

    allowed_roles = []

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in self.allowed_roles
        )


class IsAdmin(RolePermission):
    """
    ADMIN only.
    """

    allowed_roles = ["ADMIN"]


class IsManager(RolePermission):
    """
    ADMIN and MANAGER.
    """

    allowed_roles = ["ADMIN", "MANAGER"]


class IsSupervisor(RolePermission):
    """
    ADMIN, MANAGER and SUPERVISOR.
    """

    allowed_roles = [
        "ADMIN",
        "MANAGER",
        "SUPERVISOR",
    ]


class IsOperationalUser(RolePermission):
    """
    All authenticated EnterpriseOps roles.
    """

    allowed_roles = [
        "ADMIN",
        "MANAGER",
        "SUPERVISOR",
        "TECHNICIAN",
    ]