"""Dashboard aggregation views."""
from datetime import timedelta
from django.db.models import Count
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.threat_intel.models import ThreatIntel
from apps.alerts.models import Alert


class DashboardSummaryView(generics.GenericAPIView):
    """Today's summary: threat count, active alerts, pending intel."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        return Response({
            "success": True,
            "data": {
                "today_threats": ThreatIntel.objects.filter(created_at__gte=today).count(),
                "active_alerts": Alert.objects.filter(status__in=["pending", "processing"]).count(),
                "pending_intel": ThreatIntel.objects.filter(status="new").count(),
                "total_threats": ThreatIntel.objects.count(),
            },
            "message": None,
            "meta": None,
        })


class SeverityDistributionView(generics.GenericAPIView):
    """Threat severity distribution."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = (
            ThreatIntel.objects
            .values("severity")
            .annotate(count=Count("id"))
            .order_by("severity")
        )
        return Response({
            "success": True, "data": list(data), "message": None, "meta": None,
        })


class TypeDistributionView(generics.GenericAPIView):
    """Top 10 threat types."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = (
            ThreatIntel.objects
            .values("threat_type")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )
        return Response({
            "success": True, "data": list(data), "message": None, "meta": None,
        })


class TrendView(generics.GenericAPIView):
    """Threat trend aggregated by day."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        since = timezone.now() - timedelta(days=days)
        data = (
            ThreatIntel.objects
            .filter(created_at__gte=since)
            .extra({"date": "date(created_at)"})
            .values("date")
            .annotate(count=Count("id"))
            .order_by("date")
        )
        return Response({
            "success": True, "data": list(data), "message": None, "meta": None,
        })


class RecentThreatsView(generics.GenericAPIView):
    """Most recent threat intel (latest 10)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        threats = ThreatIntel.objects.select_related("created_by").order_by("-created_at")[:10]
        return Response({
            "success": True,
            "data": [
                {
                    "id": str(t.id),
                    "title": t.title,
                    "severity": t.severity,
                    "threat_type": t.threat_type,
                    "status": t.status,
                    "created_by": t.created_by.username if t.created_by else None,
                    "created_at": t.created_at,
                }
                for t in threats
            ],
            "message": None,
            "meta": None,
        })


class RecentAlertsView(generics.GenericAPIView):
    """Most recent alerts (latest 10)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        alerts = Alert.objects.select_related("rule").order_by("-created_at")[:10]
        return Response({
            "success": True,
            "data": [
                {
                    "id": str(a.id),
                    "title": a.title,
                    "severity": a.severity,
                    "status": a.status,
                    "rule_name": a.rule.name if a.rule else None,
                    "created_at": a.created_at,
                }
                for a in alerts
            ],
            "message": None,
            "meta": None,
        })


class SourceDistributionView(generics.GenericAPIView):
    """Threat source distribution."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = (
            ThreatIntel.objects
            .values("source")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )
        return Response({
            "success": True, "data": list(data), "message": None, "meta": None,
        })
