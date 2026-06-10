"""ThreatIntel views."""
from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q

from .models import ThreatIntel, ThreatIntelRelation, Tag
from .serializers import (
    ThreatIntelListSerializer, ThreatIntelDetailSerializer,
    ThreatIntelCreateSerializer, ThreatIntelRelationSerializer,
    BatchDeleteSerializer, BatchTagSerializer, TagSerializer,
)
from .filters import ThreatIntelFilter
from apps.users.permissions import RolePermission
from apps.users.models import AuditLog


class ThreatIntelViewSet(viewsets.ModelViewSet):
    """Threat intelligence CRUD with filtering, search, batch operations."""
    queryset = ThreatIntel.objects.select_related(
        "created_by", "updated_by"
    ).prefetch_related("tags", "iocs").all()
    filterset_class = ThreatIntelFilter
    search_fields = ["title", "description", "source"]
    ordering_fields = ["created_at", "severity", "status", "threat_type"]

    def get_serializer_class(self):
        if self.action == "list":
            return ThreatIntelListSerializer
        if self.action in ("create", "update", "partial_update"):
            return ThreatIntelCreateSerializer
        return ThreatIntelDetailSerializer

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAuthenticated(), RolePermission()]
        return [IsAuthenticated()]

    @property
    def required_permission(self):
        if self.action == "destroy":
            return "delete_threatintel"
        return None

    def perform_create(self, serializer):
        threat = serializer.save()
        AuditLog.objects.create(
            user=self.request.user, action="create", module="threat_intel",
            object_id=str(threat.id), object_repr=threat.title,
        )

    def perform_update(self, serializer):
        threat = serializer.save()
        AuditLog.objects.create(
            user=self.request.user, action="update", module="threat_intel",
            object_id=str(threat.id), object_repr=threat.title,
        )

    def perform_destroy(self, instance):
        AuditLog.objects.create(
            user=self.request.user, action="delete", module="threat_intel",
            object_id=str(instance.id), object_repr=instance.title,
        )
        instance.delete()

    # ─── Batch Operations ────────────────────────────────────────────

    @action(detail=False, methods=["post"])
    def batch_delete(self, request):
        serializer = BatchDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        count, _ = ThreatIntel.objects.filter(id__in=serializer.validated_data["ids"]).delete()
        return Response({
            "success": True, "data": {"deleted": count},
            "message": f"已删除 {count} 条情报", "meta": None,
        })

    @action(detail=False, methods=["post"])
    def batch_tag(self, request):
        serializer = BatchTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        threats = ThreatIntel.objects.filter(id__in=serializer.validated_data["ids"])
        tags = Tag.objects.filter(id__in=serializer.validated_data["tag_ids"])
        for threat in threats:
            threat.tags.add(*tags)
        return Response({
            "success": True, "data": {"updated": threats.count()},
            "message": f"已更新 {threats.count()} 条情报标签", "meta": None,
        })

    @action(detail=False, methods=["get"])
    def export(self, request):
        """Export filtered threat intel as JSON."""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = ThreatIntelListSerializer(queryset[:1000], many=True)
        return Response({"success": True, "data": serializer.data, "message": None, "meta": None})

    # ─── Relations ───────────────────────────────────────────────────

    @action(detail=True, methods=["get"])
    def relations(self, request, pk=None):
        threat = self.get_object()
        relations = ThreatIntelRelation.objects.filter(
            Q(source_intel=threat) | Q(target_intel=threat)
        )
        serializer = ThreatIntelRelationSerializer(relations, many=True)
        return Response({"success": True, "data": serializer.data, "message": None, "meta": None})

    @action(detail=True, methods=["post"])
    def relations(self, request, pk=None):
        threat = self.get_object()
        serializer = ThreatIntelRelationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"success": True, "data": serializer.data, "message": "关联成功", "meta": None})


class TagViewSet(mixins.ListModelMixin,
                 mixins.CreateModelMixin,
                 mixins.DestroyModelMixin,
                 mixins.UpdateModelMixin,
                 viewsets.GenericViewSet):
    """Tag CRUD."""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
