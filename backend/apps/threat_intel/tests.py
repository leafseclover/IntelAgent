"""Tests for threat_intel app."""
import pytest
from django.urls import reverse
from rest_framework import status
from apps.threat_intel.models import ThreatIntel


@pytest.fixture
def sample_threat(auth_client):
    """Create a sample threat for testing."""
    url = reverse("threats-list")
    data = {
        "title": "Test Threat",
        "threat_type": "malware",
        "severity": "high",
        "source": "test_source",
        "description": "A test threat for testing",
    }
    response = auth_client.post(url, data, format="json")
    return response.data["data"]


class TestThreatIntelAPI:
    """Threat intelligence CRUD + filter tests."""

    def test_create_threat(self, auth_client):
        url = reverse("threats-list")
        data = {
            "title": "Test Malware",
            "threat_type": "malware",
            "severity": "critical",
            "source": "internal",
        }
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["data"]["title"] == "Test Malware"

    def test_list_threats(self, auth_client, sample_threat):
        url = reverse("threats-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True

    def test_detail_threat(self, auth_client, sample_threat):
        url = reverse("threats-detail", args=[sample_threat["id"]])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["title"] == "Test Threat"

    def test_filter_by_severity(self, auth_client, sample_threat):
        url = reverse("threats-list")
        response = auth_client.get(url, {"severity": "high"})
        assert response.status_code == status.HTTP_200_OK

    def test_search_threats(self, auth_client, sample_threat):
        url = reverse("threats-list")
        response = auth_client.get(url, {"search": "Test"})
        assert response.status_code == status.HTTP_200_OK

    def test_delete_threat(self, auth_client, sample_threat):
        url = reverse("threats-detail", args=[sample_threat["id"]])
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT


class TestDashboardAPI:
    """Dashboard aggregation API tests."""

    def test_summary(self, auth_client):
        url = reverse("dash-summary")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert "today_threats" in response.data["data"]

    def test_severity_distribution(self, auth_client):
        url = reverse("dash-severity")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_recent_threats(self, auth_client):
        url = reverse("dash-recent-threats")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK


class TestCollectorAPI:
    """Collector import API tests."""

    def test_download_template(self, auth_client):
        url = reverse("download-template", args=["csv"])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_import_requires_file(self, auth_client):
        url = reverse("file-import")
        response = auth_client.post(url, {}, format="multipart")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
