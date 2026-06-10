"""Root URL configuration."""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

api_prefix = "api/v1/"

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),
    # API Docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # API Modules
    path(f"{api_prefix}auth/", include("apps.users.urls.auth")),
    path(f"{api_prefix}users/", include("apps.users.urls.users")),
    path(f"{api_prefix}roles/", include("apps.users.urls.roles")),
    path(f"{api_prefix}audit-logs/", include("apps.users.urls.audit")),
    path(f"{api_prefix}threats/", include("apps.threat_intel.urls")),
    path(f"{api_prefix}tags/", include("apps.threat_intel.urls_tags")),
    path(f"{api_prefix}dashboard/", include("apps.dashboard.urls")),
    path(f"{api_prefix}alerts/", include("apps.alerts.urls")),
    path(f"{api_prefix}alert-rules/", include("apps.alerts.urls_rules")),
    path(f"{api_prefix}notifications/", include("apps.alerts.urls_notifications")),
    path(f"{api_prefix}collector/", include("apps.collector.urls")),
]
