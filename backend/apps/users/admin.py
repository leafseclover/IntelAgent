"""User admin configuration."""
from django.contrib import admin
from .models import User, Role, AuditLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "role", "is_active", "date_joined"]
    search_fields = ["username", "email"]
    list_filter = ["role", "is_active"]


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["name", "is_system", "created_at"]


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ["user", "action", "module", "created_at"]
    list_filter = ["action", "module"]
    readonly_fields = list_display + ["object_id", "object_repr", "detail", "ip_address"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
