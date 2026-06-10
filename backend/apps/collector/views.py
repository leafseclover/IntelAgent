"""Collector views for file import."""
from rest_framework import generics, status, mixins, viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.http import FileResponse

from .models import ImportTask
from .serializers import ImportTaskSerializer, FileUploadSerializer
from .tasks import process_import_task
from apps.users.models import AuditLog


class FileImportView(generics.GenericAPIView):
    """Upload file for threat intelligence import."""
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = FileUploadSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task = ImportTask.objects.create(
            file=serializer.validated_data["file"],
            file_type=serializer.validated_data["file_type"],
            created_by=request.user,
        )

        process_import_task.delay(str(task.id))

        AuditLog.objects.create(
            user=request.user, action="import", module="collector",
            object_id=str(task.id),
            object_repr=f"{task.file_type} import",
        )

        return Response({
            "success": True,
            "data": ImportTaskSerializer(task).data,
            "message": "文件已接收，正在处理",
            "meta": None,
        }, status=status.HTTP_202_ACCEPTED)


class ImportTaskViewSet(mixins.ListModelMixin,
                        mixins.RetrieveModelMixin,
                        viewsets.GenericViewSet):
    """Import task list and detail."""
    serializer_class = ImportTaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ImportTask.objects.filter(created_by=self.request.user)


class TemplateDownloadView(generics.GenericAPIView):
    """Download import template files."""
    permission_classes = [IsAuthenticated]

    def get(self, request, file_type):
        import csv
        import io

        if file_type not in ("csv", "json", "xlsx"):
            return Response({
                "success": False, "data": None,
                "message": "不支持的格式，支持: csv, json, xlsx",
                "meta": None,
            }, status=status.HTTP_400_BAD_REQUEST)

        headers = ["title", "threat_type", "severity", "source", "description"]
        if file_type == "csv":
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(headers)
            writer.writerow(["示例威胁", "malware", "high", "internal", "威胁描述"])
            buf.seek(0)
            return FileResponse(
                buf, as_attachment=True,
                filename="import_template.csv",
                content_type="text/csv",
            )
        elif file_type == "json":
            import json
            data = [dict(zip(headers, ["示例威胁", "malware", "high", "internal", "威胁描述"]))]
            return Response(data)
