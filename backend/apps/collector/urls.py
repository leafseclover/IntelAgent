"""Collector URL patterns."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FileImportView, ImportTaskViewSet, TemplateDownloadView

router = DefaultRouter()
router.register("import-tasks", ImportTaskViewSet, basename="import-tasks")

urlpatterns = [
    path("import/", FileImportView.as_view(), name="file-import"),
    path("templates/<str:file_type>/", TemplateDownloadView.as_view(), name="download-template"),
    path("", include(router.urls)),
]
