"""ThreatIntel serializers."""
from rest_framework import serializers
from .models import ThreatIntel, ThreatIntelRelation, IOC, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"


class IOCSerializer(serializers.ModelSerializer):
    class Meta:
        model = IOC
        fields = "__all__"
        read_only_fields = ["id", "first_seen", "last_seen"]


class ThreatIntelListSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username", read_only=True, default=None
    )
    ioc_count = serializers.SerializerMethodField()

    class Meta:
        model = ThreatIntel
        fields = [
            "id", "title", "threat_type", "severity", "source",
            "status", "tags", "created_by_name", "ioc_count",
            "created_at", "updated_at",
        ]

    @staticmethod
    def get_ioc_count(obj):
        return obj.iocs.count()


class ThreatIntelDetailSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    iocs = IOCSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.username", read_only=True, default=None
    )
    updated_by_name = serializers.CharField(
        source="updated_by.username", read_only=True, default=None
    )

    class Meta:
        model = ThreatIntel
        fields = "__all__"


class ThreatIntelCreateSerializer(serializers.ModelSerializer):
    ioc_values = serializers.ListField(
        child=serializers.DictField(), write_only=True, required=False
    )

    class Meta:
        model = ThreatIntel
        fields = [
            "title", "description", "threat_type", "severity",
            "source", "source_url", "status", "affected_systems",
            "tags", "ioc_values",
        ]

    def create(self, validated_data):
        ioc_data = validated_data.pop("ioc_values", [])
        user = self.context["request"].user
        validated_data["created_by"] = user
        validated_data["updated_by"] = user
        threat = super().create(validated_data)
        self._create_iocs(threat, ioc_data)
        return threat

    def update(self, instance, validated_data):
        ioc_data = validated_data.pop("ioc_values", [])
        validated_data["updated_by"] = self.context["request"].user
        threat = super().update(instance, validated_data)
        if ioc_data:
            threat.iocs.clear()
            self._create_iocs(threat, ioc_data)
        return threat

    @staticmethod
    def _create_iocs(threat, ioc_data):
        for item in ioc_data:
            ioc, _ = IOC.objects.get_or_create(
                ioc_type=item.get("ioc_type"),
                value=item.get("value"),
                defaults={"description": item.get("description", "")},
            )
            threat.iocs.add(ioc)


class BatchDeleteSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.UUIDField())


class BatchTagSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.UUIDField())
    tag_ids = serializers.ListField(child=serializers.UUIDField())


class ThreatIntelRelationSerializer(serializers.ModelSerializer):
    source_title = serializers.CharField(
        source="source_intel.title", read_only=True
    )
    target_title = serializers.CharField(
        source="target_intel.title", read_only=True
    )

    class Meta:
        model = ThreatIntelRelation
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
