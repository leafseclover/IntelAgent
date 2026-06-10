"""Collector serializers."""
from rest_framework import serializers
from .models import ImportTask


class ImportTaskSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(
        source="created_by.username", read_only=True, default=None
    )

    class Meta:
        model = ImportTask
        fields = "__all__"
        read_only_fields = [
            "id", "status", "total_rows", "success_rows",
            "failed_rows", "error_log", "created_by",
            "created_at", "started_at", "completed_at",
        ]


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    file_type = serializers.ChoiceField(choices=["csv", "json", "xlsx"])
