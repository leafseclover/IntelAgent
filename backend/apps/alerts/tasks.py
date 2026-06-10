"""Celery tasks for alert checking."""
from celery import shared_task
from django.db.models import Q


@shared_task
def check_alert_rules_for_threat(threat_id):
    """Check all enabled alert rules against a threat intel record."""
    from .models import AlertRule, Alert, Notification
    from apps.threat_intel.models import ThreatIntel

    try:
        threat = ThreatIntel.objects.get(id=threat_id)
    except ThreatIntel.DoesNotExist:
        return f"ThreatIntel {threat_id} not found"

    triggered_count = 0
    rules = AlertRule.objects.filter(enabled=True)

    for rule in rules:
        if _match_conditions(rule.conditions, threat):
            alert = Alert.objects.create(
                rule=rule,
                title=f"[{rule.name}] {threat.title}",
                description=threat.description[:1000],
                severity=threat.severity,
                related_intel=threat,
            )
            _create_notifications(rule, alert)
            triggered_count += 1

    return f"Checked {rules.count()} rules, {triggered_count} triggered"


def _match_conditions(conditions, threat):
    """Match JSON conditions against a threat intel record. All conditions must match (AND)."""
    if not conditions:
        return False
    for cond in conditions:
        field = cond.get("field")
        operator = cond.get("operator", "eq")
        value = cond.get("value")
        actual = getattr(threat, field, None)
        if actual is None:
            return False
        if operator == "eq" and actual != value:
            return False
        if operator == "in" and actual not in (value or []):
            return False
        if operator == "ne" and actual == value:
            return False
    return True


def _create_notifications(rule, alert):
    """Create notifications for users with roles specified in the rule."""
    from .models import Notification
    roles = rule.notify_roles.all()
    if not roles:
        return
    from apps.users.models import User
    users = User.objects.filter(role__in=roles, is_active=True)
    notifications = [
        Notification(
            user=user, alert=alert,
            title=alert.title,
            content=alert.description[:200],
            notification_type="alert",
        )
        for user in users
    ]
    Notification.objects.bulk_create(notifications)
