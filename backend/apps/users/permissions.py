"""Custom permission classes."""
from rest_framework import permissions


class RolePermission(permissions.BasePermission):
    """Check if user's role has the required permission codename."""

    def has_permission(self, request, view):
        required_perm = getattr(view, "required_permission", None)
        if not required_perm:
            return True
        user = request.user
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        if user.role is None:
            return False
        return user.role.permissions.filter(codename=required_perm).exists()


class IsAdminUser(permissions.BasePermission):
    """Only admin role users."""

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_superuser
        )


class IsSelfOrAdmin(permissions.BasePermission):
    """Allow access if user is accessing their own data or is admin."""

    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.is_superuser
