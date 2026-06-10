"""Celery tasks for async file import."""
import traceback
from datetime import datetime
from celery import shared_task
from django.utils import timezone

from .models import ImportTask
from .parsers import get_parser
from apps.threat_intel.models import ThreatIntel


@shared_task
def process_import_task(task_id: str):
    """Process an import task asynchronously."""
    try:
        task = ImportTask.objects.get(id=task_id)
    except ImportTask.DoesNotExist:
        return f"ImportTask {task_id} not found"

    task.status = "processing"
    task.started_at = timezone.now()
    task.save()

    try:
        parser = get_parser(task.file_type)
        if not parser:
            task.status = "failed"
            task.error_log = f"Unsupported file type: {task.file_type}"
            task.completed_at = timezone.now()
            task.save()
            return task.error_log

        with task.file.open("rb") as f:
            records = parser(f)

        task.total_rows = len(records)
        success = 0
        failed = 0
        errors = []

        for i, record in enumerate(records):
            try:
                title = record.get("title") or record.get("标题", "")
                if not title:
                    raise ValueError(f"Row {i + 1}: missing title")

                threat_type = _map_field(
                    record, "threat_type", "威胁类型", "other"
                )
                severity = _map_field(
                    record, "severity", "严重级别", "medium"
                )
                source = record.get("source") or record.get("来源", "manual_import")

                ThreatIntel.objects.create(
                    title=title,
                    description=record.get("description") or record.get("描述", ""),
                    threat_type=threat_type,
                    severity=severity,
                    source=source,
                    status="new",
                )
                success += 1
            except Exception as e:
                failed += 1
                errors.append(f"Row {i + 2}: {str(e)}")

        task.success_rows = success
        task.failed_rows = failed
        task.error_log = "\n".join(errors) if errors else ""
        task.status = "completed" if failed == 0 else "failed"
        task.completed_at = timezone.now()
        task.save()

    except Exception as e:
        task.status = "failed"
        task.error_log = traceback.format_exc()
        task.completed_at = timezone.now()
        task.save()


def _map_field(record: dict, *keys: str, default=None) -> str:
    """Get the first non-empty field value from record."""
    for key in keys:
        val = record.get(key)
        if val:
            return val
    return default
