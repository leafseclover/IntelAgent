"""Alert rule URL patterns."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AlertRuleViewSet

router = DefaultRouter()
router.register("", AlertRuleViewSet, basename="alert-rules")

urlpatterns = [path("", include(router.urls))]
