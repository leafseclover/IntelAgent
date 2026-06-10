"""Signals: trigger alert checks when threat intel is created/updated."""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ThreatIntel
from apps.alerts.tasks import check_alert_rules_for_threat


@receiver(post_save, sender=ThreatIntel)
def threat_intel_post_save(sender, instance, created, **kwargs):
    """Trigger alert rule checking after threat intel is saved."""
    check_alert_rules_for_threat.delay(str(instance.id))
