"""Dashboard URL patterns."""
from django.urls import path
from .views import (
    DashboardSummaryView, SeverityDistributionView, TypeDistributionView,
    TrendView, RecentThreatsView, RecentAlertsView, SourceDistributionView,
)

urlpatterns = [
    path("summary/", DashboardSummaryView.as_view(), name="dash-summary"),
    path("severity-distribution/", SeverityDistributionView.as_view(), name="dash-severity"),
    path("type-distribution/", TypeDistributionView.as_view(), name="dash-types"),
    path("trend/", TrendView.as_view(), name="dash-trend"),
    path("recent-threats/", RecentThreatsView.as_view(), name="dash-recent-threats"),
    path("recent-alerts/", RecentAlertsView.as_view(), name="dash-recent-alerts"),
    path("source-distribution/", SourceDistributionView.as_view(), name="dash-sources"),
]
