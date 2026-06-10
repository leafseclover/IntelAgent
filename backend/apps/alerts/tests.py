"""Tests for alerts app - AlertRule, Alert, and Notification APIs."""
import pytest
from django.urls import reverse
from rest_framework import status
from apps.alerts.models import AlertRule, Alert, Notification
from apps.users.models import User


class TestAlertRuleAPI:
    """Alert rule CRUD API tests."""

    def test_list_rules(self, auth_client):
        """Should return empty list when no rules exist."""
        url = reverse("alert-rules-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True

    def test_create_rule(self, auth_client):
        """Should create a new alert rule."""
        url = reverse("alert-rules-list")
        data = {
            "name": "High Severity Alert",
            "description": "Triggers on high severity threats",
            "conditions": [{"field": "severity", "operator": "eq", "value": "high"}],
            "enabled": True,
        }
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["name"] == "High Severity Alert"
        assert AlertRule.objects.count() == 1

    def test_create_rule_requires_name(self, auth_client):
        """Should fail when name is missing."""
        url = reverse("alert-rules-list")
        response = auth_client.post(url, {"enabled": True}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_retrieve_rule(self, auth_client, alert_rule):
        """Should return rule details by ID."""
        url = reverse("alert-rules-detail", args=[alert_rule.id])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == alert_rule.name

    def test_update_rule(self, auth_client, alert_rule):
        """Should update an existing rule."""
        url = reverse("alert-rules-detail", args=[alert_rule.id])
        response = auth_client.put(url, {"name": "Updated Rule"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        alert_rule.refresh_from_db()
        assert alert_rule.name == "Updated Rule"

    def test_delete_rule(self, auth_client, alert_rule):
        """Should delete a rule."""
        url = reverse("alert-rules-detail", args=[alert_rule.id])
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert AlertRule.objects.count() == 0

    def test_unauthenticated_cannot_create(self, api_client):
        """Should reject unauthenticated requests."""
        url = reverse("alert-rules-list")
        response = api_client.post(url, {"name": "Test"}, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestAlertAPI:
    """Alert list, detail, and status update API tests."""

    def test_list_alerts(self, auth_client):
        """Should return paginated alert list."""
        url = reverse("alerts-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True

    def test_list_alerts_with_filter(self, auth_client, alert_item):
        """Should filter alerts by severity."""
        url = reverse("alerts-list")
        response = auth_client.get(url, {"severity": "high"})
        assert response.status_code == status.HTTP_200_OK

    def test_retrieve_alert_detail(self, auth_client, alert_item):
        """Should return full alert details."""
        url = reverse("alerts-detail", args=[alert_item.id])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        # Retrieve returns raw serializer data, not envelope-wrapped
        assert response.data["title"] == alert_item.title

    def test_update_alert_status(self, auth_client, alert_item):
        """Should update alert status."""
        url = reverse("alerts-detail", args=[alert_item.id])
        response = auth_client.patch(url, {"status": "resolved"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        alert_item.refresh_from_db()
        assert alert_item.status == "resolved"

    def test_retrieve_alert_unauthenticated(self, api_client, alert_item):
        """Should reject unauthenticated detail access."""
        url = reverse("alerts-detail", args=[alert_item.id])
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestNotificationAPI:
    """Notification list, read, and unread_count API tests."""

    def test_list_notifications(self, auth_client, notification):
        """Should return user's notifications."""
        url = reverse("notifications-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True

    def test_unread_count(self, auth_client, notification):
        """Should return unread notification count."""
        url = reverse("notifications-unread-count")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["count"] >= 1

    def test_mark_as_read(self, auth_client, notification):
        """Should mark a single notification as read."""
        url = reverse("notifications-read", args=[notification.id])
        response = auth_client.patch(url)
        assert response.status_code == status.HTTP_200_OK
        notification.refresh_from_db()
        assert notification.is_read is True

    def test_read_all(self, auth_client, notification):
        """Should mark all notifications as read."""
        # Create a second notification
        Notification.objects.create(
            user=auth_client.handler._force_user,
            title="Test 2",
            notification_type="system",
        )
        url = reverse("notifications-read-all")
        response = auth_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert Notification.objects.filter(is_read=False).count() == 0


# ─── Fixtures ──────────────────────────────────────────────────────────────


@pytest.fixture
def alert_rule(db, admin_user):
    """Create a sample alert rule."""
    return AlertRule.objects.create(
        name="Test Rule",
        description="A test rule",
        conditions=[{"field": "severity", "operator": "eq", "value": "high"}],
        created_by=admin_user,
    )


@pytest.fixture
def alert_item(db, alert_rule, admin_user):
    """Create a sample alert."""
    return Alert.objects.create(
        rule=alert_rule,
        title="Test Alert",
        description="A test alert",
        severity="high",
        status="pending",
        assigned_to=admin_user,
    )


@pytest.fixture
def notification(db, alert_item, admin_user):
    """Create a sample notification."""
    return Notification.objects.create(
        user=admin_user,
        alert=alert_item,
        title="Test Notification",
        content="Test content",
        notification_type="alert",
    )
