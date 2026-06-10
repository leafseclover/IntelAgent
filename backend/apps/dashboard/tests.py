"""Tests for dashboard app - aggregation and statistics views."""
import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from apps.threat_intel.models import ThreatIntel
from apps.alerts.models import Alert


class TestDashboardSummary:
    """Dashboard summary API tests."""

    def test_summary_empty(self, auth_client):
        """Should return zero counts when no data exists."""
        url = reverse("dash-summary")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["today_threats"] == 0
        assert response.data["data"]["active_alerts"] == 0
        assert response.data["data"]["total_threats"] == 0

    def test_summary_with_data(self, auth_client, sample_threat, alert_item):
        """Should return correct counts with data present."""
        url = reverse("dash-summary")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["total_threats"] >= 1

    def test_summary_unauthenticated(self, api_client):
        """Should reject unauthenticated requests."""
        url = reverse("dash-summary")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestSeverityDistribution:
    """Severity distribution API tests."""

    def test_severity_distribution_empty(self, auth_client):
        """Should return empty list when no threats."""
        url = reverse("dash-severity")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"] == []

    def test_severity_distribution_with_data(self, auth_client, sample_threat):
        """Should return severity counts."""
        url = reverse("dash-severity")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1


class TestTypeDistribution:
    """Threat type distribution API tests."""

    def test_type_distribution_empty(self, auth_client):
        """Should return empty list."""
        url = reverse("dash-types")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_type_distribution_with_data(self, auth_client, sample_threat):
        """Should return top 10 threat types."""
        url = reverse("dash-types")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        # Should include "malware" from sample_threat
        types = {item["threat_type"] for item in response.data["data"]}
        assert "malware" in types


class TestTrendAPI:
    """Threat trend API tests."""

    def test_trend_default_days(self, auth_client, sample_threat):
        """Should return trend with default 30 days."""
        url = reverse("dash-trend")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data["data"], list)

    def test_trend_custom_days(self, auth_client):
        """Should accept custom days parameter."""
        url = reverse("dash-trend")
        response = auth_client.get(url, {"days": "7"})
        assert response.status_code == status.HTTP_200_OK


class TestRecentThreats:
    """Recent threats API tests."""

    def test_recent_threats(self, auth_client, sample_threat):
        """Should return latest 10 threats."""
        url = reverse("dash-recent-threats")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1
        assert response.data["data"][0]["title"] == "Dashboard Test Threat"

    def test_recent_threats_empty(self, auth_client):
        """Should return empty list."""
        url = reverse("dash-recent-threats")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"] == []


class TestRecentAlerts:
    """Recent alerts API tests."""

    def test_recent_alerts(self, auth_client, alert_item):
        """Should return latest 10 alerts."""
        url = reverse("dash-recent-alerts")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1

    def test_recent_alerts_empty(self, auth_client):
        """Should return empty list."""
        url = reverse("dash-recent-alerts")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"] == []


class TestSourceDistribution:
    """Source distribution API tests."""

    def test_source_distribution(self, auth_client, sample_threat):
        """Should return top 10 sources."""
        url = reverse("dash-sources")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        sources = {item["source"] for item in response.data["data"]}
        assert "test_source" in sources


# ─── Local Fixtures ────────────────────────────────────────────────────────


@pytest.fixture
def sample_threat(db, auth_client):
    """Create a sample threat for dashboard testing (local copy)."""
    from apps.threat_intel.models import ThreatIntel
    threat = ThreatIntel.objects.create(
        title="Dashboard Test Threat",
        threat_type="malware",
        severity="high",
        source="test_source",
        description="Created by dashboard tests",
        created_by=auth_client.handler._force_user,
    )
    return threat


@pytest.fixture
def alert_item(db, alert_rule, admin_user):
    """Create a sample alert for dashboard tests."""
    return Alert.objects.create(
        rule=alert_rule,
        title="Dashboard Test Alert",
        severity="high",
        status="pending",
    )


@pytest.fixture
def alert_rule(db, admin_user):
    """Create a sample alert rule."""
    from apps.alerts.models import AlertRule
    return AlertRule.objects.create(
        name="Dash Test Rule",
        conditions=[{"field": "severity", "operator": "eq", "value": "high"}],
        created_by=admin_user,
    )
