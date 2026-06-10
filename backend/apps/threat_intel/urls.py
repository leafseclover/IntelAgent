"""ThreatIntel URL patterns."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ThreatIntelViewSet

router = DefaultRouter()
router.register("", ThreatIntelViewSet, basename="threats")

urlpatterns = [
    path("", include(router.urls)),
]
