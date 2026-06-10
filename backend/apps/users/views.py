"""User views: auth, user management, roles, audit logs."""
import uuid
from rest_framework import viewsets, status, generics, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, login, logout
from django.utils import timezone

from .models import User, Role, AuditLog
from .serializers import (
    UserListSerializer, UserDetailSerializer, UserCreateSerializer,
    UserUpdateSerializer, ChangePasswordSerializer, LoginSerializer,
    RoleSerializer, AuditLogSerializer,
)
from .permissions import IsAdminUser, IsSelfOrAdmin


# ─── Auth Views ───────────────────────────────────────────────────────

class LoginView(generics.GenericAPIView):
    """JWT + Session dual-mode login."""
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user is None:
            return Response(
                {"success": False, "data": None, "message": "用户名或密码错误", "meta": None},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if not user.is_active:
            return Response(
                {"success": False, "data": None, "message": "账户已被禁用", "meta": None},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Session login
        login(request, user)

        # JWT tokens
        refresh = RefreshToken.for_user(user)
        AuditLog.objects.create(
            user=user, action="login", module="auth",
            ip_address=request.META.get("REMOTE_ADDR"),
        )
        return Response({
            "success": True,
            "data": {
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
                "session_id": request.session.session_key,
                "user": UserDetailSerializer(user).data,
            },
            "message": "登录成功",
            "meta": None,
        })


class LogoutView(generics.GenericAPIView):
    """Logout and blacklist refresh token."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh_token")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass
        logout(request)
        return Response({
            "success": True, "data": None, "message": "已登出", "meta": None,
        })


class MeView(generics.GenericAPIView):
    """Get current user profile."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserDetailSerializer(request.user)
        return Response({
            "success": True, "data": serializer.data, "message": None, "meta": None,
        })

    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({
            "success": True, "data": serializer.data, "message": "更新成功", "meta": None,
        })


class ChangePasswordView(generics.GenericAPIView):
    """Change current user's password."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"success": False, "data": None, "message": "原密码错误", "meta": None},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({
            "success": True, "data": None, "message": "密码修改成功", "meta": None,
        })


# ─── User Management ─────────────────────────────────────────────────

class UserViewSet(mixins.ListModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.CreateModelMixin,
                  mixins.UpdateModelMixin,
                  mixins.DestroyModelMixin,
                  viewsets.GenericViewSet):
    """User CRUD. Admin only for destructive operations."""
    queryset = User.objects.select_related("role").all()
    search_fields = ["username", "email"]
    ordering_fields = ["date_joined", "username"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        if self.action in ("update", "partial_update"):
            return UserUpdateSerializer
        if self.action == "retrieve":
            return UserDetailSerializer
        return UserListSerializer

    def get_permissions(self):
        if self.action == "retrieve":
            return [IsAuthenticated(), IsSelfOrAdmin()]
        return [IsAuthenticated(), IsAdminUser()]

    def perform_destroy(self, instance):
        AuditLog.objects.create(
            user=self.request.user, action="delete", module="users",
            object_id=str(instance.id), object_repr=instance.username,
        )
        instance.delete()


# ─── Role Management ─────────────────────────────────────────────────

class RoleViewSet(viewsets.ModelViewSet):
    """Role CRUD. Admin only."""
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    search_fields = ["name"]

    def perform_destroy(self, instance):
        if instance.is_system:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("系统角色不可删除")
        instance.delete()


# ─── Audit Log ────────────────────────────────────────────────────────

class AuditLogViewSet(mixins.ListModelMixin,
                      mixins.RetrieveModelMixin,
                      viewsets.GenericViewSet):
    """Read-only audit log. Admin only."""
    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filterset_fields = ["action", "module", "user"]
    ordering = ["-created_at"]
    ordering_fields = ["created_at"]
