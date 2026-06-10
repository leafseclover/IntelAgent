"""Collector admin."""
from django.contrib import admin
from .models import ImportTask


@admin.register(ImportTask)
class ImportTaskAdmin(admin.ModelAdmin):
    list_display = ["file_type", "status", "total_rows", "created_by", "created_at"]
    list_filter = ["status", "file_type"]
