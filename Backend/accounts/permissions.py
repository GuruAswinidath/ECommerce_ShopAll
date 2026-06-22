from rest_framework.permissions import BasePermission

from .models import ADMIN_ROLES, ROLE_SUPER_ADMIN


class IsAdminOrAbove(BasePermission):
    """Mirrors get_current_admin() in LLD §3.8 — admin, manager, or super_admin."""

    message = 'Admin access required'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in ADMIN_ROLES)


class IsSuperAdmin(BasePermission):
    """Mirrors get_super_admin() in LLD §3.8."""

    message = 'Super admin access required'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == ROLE_SUPER_ADMIN)
