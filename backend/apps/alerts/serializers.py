"""Alert serializers."""
from rest_framework import serializers
from .models import AlertRule, Alert, Notification


class AlertRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertRule
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]


class AlertListSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True, default=None)
    intel_title = serializers.CharField(
        source="related_intel.title", read_only=True, default=None
    )

    class Meta:
        model = Alert
        fields = [
            "id", "title", "severity", "status", "rule_name",
            "intel_title", "assigned_to", "created_at", "updated_at",
        ]


class AlertDetailSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source="rule.name", read_only=True, default=None)
    intel_title = serializers.CharField(
        source="related_intel.title", read_only=True, default=None
    )

    class Meta:
        model = Alert
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]


class AlertUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = ["status", "assigned_to", "resolution_notes"]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
