"""Alert views."""
from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import AlertRule, Alert, Notification
from .serializers import (
    AlertRuleSerializer, AlertListSerializer, AlertDetailSerializer,
    AlertUpdateSerializer, NotificationSerializer,
)
from apps.users.permissions import RolePermission


class AlertRuleViewSet(viewsets.ModelViewSet):
    """Alert rule CRUD."""
    queryset = AlertRule.objects.prefetch_related("notify_roles").all()
    serializer_class = AlertRuleSerializer
    search_fields = ["name"]
    filterset_fields = ["enabled"]

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAuthenticated(), RolePermission()]
        return [IsAuthenticated()]

    @property
    def required_permission(self):
        if self.action == "destroy":
            return "delete_alertrule"
        return None

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AlertViewSet(mixins.ListModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.UpdateModelMixin,
                   viewsets.GenericViewSet):
    """Alert list, detail, and status update."""
    queryset = Alert.objects.select_related("rule", "related_intel", "assigned_to").all()
    filterset_fields = ["status", "severity"]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return AlertDetailSerializer
        if self.action in ("update", "partial_update"):
            return AlertUpdateSerializer
        return AlertListSerializer


class NotificationViewSet(mixins.ListModelMixin,
                          mixins.RetrieveModelMixin,
                          viewsets.GenericViewSet):
    """User notifications."""
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return Response({
            "success": True, "data": {"count": count},
            "message": None, "meta": None,
        })

    @action(detail=True, methods=["patch"])
    def read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({
            "success": True, "data": None, "message": "已标记已读", "meta": None,
        })

    @action(detail=False, methods=["post"])
    def read_all(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({
            "success": True, "data": None, "message": "全部标记已读", "meta": None,
        })
