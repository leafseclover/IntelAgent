"""User, Role, Permission, and AuditLog models."""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _


class Role(models.Model):
    """User role with associated permissions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, verbose_name="角色名称")
    description = models.TextField(blank=True, verbose_name="角色描述")
    permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        verbose_name="权限列表",
    )
    is_system = models.BooleanField(default=False, verbose_name="系统角色")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        db_table = "users_role"
        verbose_name = "角色"
        verbose_name_plural = "角色"

    def __str__(self):
        return self.name


class User(AbstractUser):
    """Custom user model extending Django's AbstractUser."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="角色",
    )
    avatar = models.URLField(max_length=500, blank=True, verbose_name="头像")
    theme_preference = models.CharField(
        max_length=10,
        choices=[("light", "浅色"), ("dark", "深色"), ("system", "跟随系统")],
        default="system",
        verbose_name="主题偏好",
    )
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "users_user"
        verbose_name = "用户"
        verbose_name_plural = "用户"

    def __str__(self):
        return self.username


class AuditLog(models.Model):
    """Immutable audit log for security-sensitive operations."""

    ACTION_CHOICES = [
        ("login", "登录"),
        ("logout", "登出"),
        ("create", "创建"),
        ("update", "更新"),
        ("delete", "删除"),
        ("import", "导入"),
        ("export", "导出"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, verbose_name="操作用户"
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name="操作类型")
    module = models.CharField(max_length=50, verbose_name="功能模块")
    object_id = models.CharField(max_length=100, blank=True, verbose_name="对象ID")
    object_repr = models.CharField(max_length=255, blank=True, verbose_name="对象描述")
    detail = models.JSONField(default=dict, blank=True, verbose_name="详细信息")
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="IP地址")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="操作时间")

    class Meta:
        db_table = "users_audit_log"
        verbose_name = "审计日志"
        verbose_name_plural = "审计日志"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.action} - {self.module}"
