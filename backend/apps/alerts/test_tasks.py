"""Tests for alerts Celery tasks - rule matching and notification creation."""
import pytest
from unittest.mock import patch, MagicMock
from apps.alerts.tasks import _match_conditions, _create_notifications
from apps.alerts.models import AlertRule, Alert


class TestMatchConditions:
    """Unit tests for _match_conditions helper."""

    def test_eq_match(self, sample_threat):
        """Should return True when field equals value."""
        conditions = [{"field": "severity", "operator": "eq", "value": "high"}]
        assert _match_conditions(conditions, sample_threat) is True

    def test_eq_no_match(self, sample_threat):
        """Should return False when field does not equal value."""
        conditions = [{"field": "severity", "operator": "eq", "value": "critical"}]
        assert _match_conditions(conditions, sample_threat) is False

    def test_in_match(self, sample_threat):
        """Should return True when field is in value list."""
        conditions = [{"field": "severity", "operator": "in", "value": ["high", "critical"]}]
        assert _match_conditions(conditions, sample_threat) is True

    def test_in_no_match(self, sample_threat):
        """Should return False when field is not in value list."""
        conditions = [{"field": "severity", "operator": "in", "value": ["low", "medium"]}]
        assert _match_conditions(conditions, sample_threat) is False

    def test_ne_match(self, sample_threat):
        """Should return True when field is not equal to value."""
        conditions = [{"field": "severity", "operator": "ne", "value": "low"}]
        assert _match_conditions(conditions, sample_threat) is True

    def test_ne_no_match(self, sample_threat):
        """Should return False when field equals forbidden value."""
        conditions = [{"field": "severity", "operator": "ne", "value": "high"}]
        assert _match_conditions(conditions, sample_threat) is False

    def test_empty_conditions(self, sample_threat):
        """Should return False when conditions list is empty."""
        assert _match_conditions([], sample_threat) is False

    def test_none_field(self, sample_threat):
        """Should return False when threat field is None."""
        conditions = [{"field": "nonexistent_field", "operator": "eq", "value": "anything"}]
        assert _match_conditions(conditions, sample_threat) is False

    def test_multi_condition_and(self, sample_threat):
        """Should require ALL conditions to match (AND logic)."""
        conditions = [
            {"field": "severity", "operator": "eq", "value": "high"},
            {"field": "threat_type", "operator": "eq", "value": "malware"},
        ]
        assert _match_conditions(conditions, sample_threat) is True

    def test_multi_condition_one_fails(self, sample_threat):
        """Should return False when any condition fails."""
        conditions = [
            {"field": "severity", "operator": "eq", "value": "high"},
            {"field": "threat_type", "operator": "eq", "value": "ransomware"},
        ]
        assert _match_conditions(conditions, sample_threat) is False

    def test_unknown_operator(self, sample_threat):
        """Should return True when operator is unrecognized (no-op)."""
        conditions = [{"field": "severity", "operator": "gt", "value": "medium"}]
        # Operator not handled, no condition fails, so returns True
        assert _match_conditions(conditions, sample_threat) is True


class TestCreateNotifications:
    """Unit tests for _create_notifications helper."""

    def test_create_notifications(self, db, alert_rule, alert_item, admin_user):
        """Should create notifications for users in notifying roles."""
        alert_rule.notify_roles.add(admin_user.role)
        _create_notifications(alert_rule, alert_item)
        from apps.alerts.models import Notification
        assert Notification.objects.filter(user=admin_user, alert=alert_item).count() == 1

    def test_no_notifications_when_no_roles(self, db, alert_rule, alert_item):
        """Should skip when rule has no notify_roles."""
        # Remove all notify_roles from the rule
        alert_rule.notify_roles.clear()
        _create_notifications(alert_rule, alert_item)
        from apps.alerts.models import Notification
        assert Notification.objects.count() == 0


class TestCheckAlertRulesTask:
    """Integration tests for check_alert_rules_for_threat Celery task."""

    def test_rule_triggers_alert(self, db, alert_rule, sample_threat):
        """Should create alert when conditions match."""
        from apps.alerts.tasks import check_alert_rules_for_threat
        check_alert_rules_for_threat(str(sample_threat.id))
        assert Alert.objects.filter(rule=alert_rule).count() == 1

    def test_rule_does_not_trigger(self, db, sample_threat):
        """Should not create alert when no rules match."""
        AlertRule.objects.create(
            name="Never Match",
            conditions=[{"field": "severity", "operator": "eq", "value": "critical"}],
        )
        from apps.alerts.tasks import check_alert_rules_for_threat
        check_alert_rules_for_threat(str(sample_threat.id))
        assert Alert.objects.count() == 0

    def test_disabled_rule_skipped(self, db, sample_threat):
        """Should skip disabled rules."""
        AlertRule.objects.create(
            name="Disabled Rule",
            conditions=[{"field": "severity", "operator": "eq", "value": "high"}],
            enabled=False,
        )
        from apps.alerts.tasks import check_alert_rules_for_threat
        check_alert_rules_for_threat(str(sample_threat.id))
        assert Alert.objects.count() == 0

    def test_nonexistent_threat(self, db):
        """Should handle nonexistent threat ID gracefully."""
        from apps.alerts.tasks import check_alert_rules_for_threat
        result = check_alert_rules_for_threat("00000000-0000-0000-0000-000000000000")
        assert "not found" in result


# ─── Fixtures ──────────────────────────────────────────────────────────────


@pytest.fixture
def sample_threat(db, admin_user):
    """Create a sample threat for task tests."""
    from apps.threat_intel.models import ThreatIntel
    return ThreatIntel.objects.create(
        title="Task Test Threat",
        threat_type="malware",
        severity="high",
        source="test",
        created_by=admin_user,
    )


@pytest.fixture
def alert_rule(db, admin_user):
    """Create a sample alert rule for task tests."""
    from apps.users.models import Role
    role, _ = Role.objects.get_or_create(name="analyst_role")
    admin_user.role = role
    admin_user.save()
    rule = AlertRule.objects.create(
        name="Task Test Rule",
        conditions=[{"field": "severity", "operator": "eq", "value": "high"}],
        created_by=admin_user,
    )
    rule.notify_roles.add(role)
    return rule


@pytest.fixture
def alert_item(db, alert_rule, admin_user):
    """Create a sample alert for task tests."""
    return Alert.objects.create(
        rule=alert_rule,
        title="Task Test Alert",
        severity="high",
        status="pending",
    )
