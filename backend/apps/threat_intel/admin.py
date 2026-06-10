"""ThreatIntel admin."""
from django.contrib import admin
from .models import ThreatIntel, IOC, Tag, ThreatIntelRelation


@admin.register(ThreatIntel)
class ThreatIntelAdmin(admin.ModelAdmin):
    list_display = ["title", "threat_type", "severity", "status", "source", "created_at"]
    list_filter = ["threat_type", "severity", "status"]
    search_fields = ["title", "source"]


@admin.register(IOC)
class IOCAdmin(admin.ModelAdmin):
    list_display = ["ioc_type", "value", "is_active", "first_seen"]
    list_filter = ["ioc_type", "is_active"]
    search_fields = ["value"]


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "color", "created_at"]


@admin.register(ThreatIntelRelation)
class ThreatIntelRelationAdmin(admin.ModelAdmin):
    list_display = ["source_intel", "relation_type", "target_intel"]
