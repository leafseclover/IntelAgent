"""ThreatIntel advanced filters."""
import django_filters
from .models import ThreatIntel


class ThreatIntelFilter(django_filters.FilterSet):
    """Multi-condition filter for threat intelligence."""

    threat_type = django_filters.ChoiceFilter(choices=ThreatIntel.THREAT_TYPE_CHOICES)
    severity = django_filters.ChoiceFilter(choices=ThreatIntel.SEVERITY_CHOICES)
    status = django_filters.ChoiceFilter(choices=ThreatIntel.STATUS_CHOICES)
    source = django_filters.CharFilter(lookup_expr="icontains")
    tag = django_filters.UUIDFilter(field_name="tags__id")

    created_after = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="lte")

    title = django_filters.CharFilter(lookup_expr="icontains")
    description = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = ThreatIntel
        fields = [
            "threat_type", "severity", "status", "source",
            "tag", "created_after", "created_before",
            "title", "description",
        ]
