"""Import task models."""
import uuid
from django.db import models
from django.conf import settings


class ImportTask(models.Model):
    """Track file import jobs."""

    STATUS_CHOICES = [
        ("pending", "待处理"),
        ("processing", "处理中"),
        ("completed", "已完成"),
        ("failed", "失败"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.FileField(upload_to="imports/%Y/%m/%d/", verbose_name="上传文件")
    file_type = models.CharField(
        max_length=10, choices=[
            ("csv", "CSV"), ("json", "JSON"), ("xlsx", "Excel"),
        ],
        verbose_name="文件类型",
    )
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default="pending",
        verbose_name="状态",
    )
    total_rows = models.IntegerField(default=0, verbose_name="总行数")
    success_rows = models.IntegerField(default=0, verbose_name="成功行数")
    failed_rows = models.IntegerField(default=0, verbose_name="失败行数")
    error_log = models.TextField(blank=True, verbose_name="错误日志")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, verbose_name="上传人",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    started_at = models.DateTimeField(null=True, blank=True, verbose_name="开始时间")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="完成时间")

    class Meta:
        db_table = "import_task"
        verbose_name = "导入任务"
        verbose_name_plural = "导入任务"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.file_type} - {self.status}"
