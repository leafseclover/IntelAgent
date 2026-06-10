"""Tests for collector app - file import, import tasks, and parsers."""
import io
import json
import csv
import pytest
from django.urls import reverse
from rest_framework import status
from apps.collector.models import ImportTask
from apps.collector.parsers import parse_csv, parse_json, parse_excel, get_parser


class TestFileImportAPI:
    """File upload import API tests."""

    def test_import_csv(self, auth_client):
        """Should accept CSV file upload and create ImportTask."""
        url = reverse("file-import")
        csv_file = io.BytesIO(b"title,threat_type,severity,source\nTest,malware,high,internal")
        csv_file.name = "test.csv"
        response = auth_client.post(
            url, {"file": csv_file, "file_type": "csv"}, format="multipart"
        )
        assert response.status_code == status.HTTP_202_ACCEPTED
        assert response.data["success"] is True
        assert ImportTask.objects.count() == 1

    def test_import_json(self, auth_client):
        """Should accept JSON file upload and create ImportTask."""
        url = reverse("file-import")
        json_data = json.dumps([
            {"title": "Test", "threat_type": "malware", "severity": "high", "source": "internal"}
        ])
        json_file = io.BytesIO(json_data.encode("utf-8"))
        json_file.name = "test.json"
        response = auth_client.post(
            url, {"file": json_file, "file_type": "json"}, format="multipart"
        )
        assert response.status_code == status.HTTP_202_ACCEPTED

    def test_import_requires_file(self, auth_client):
        """Should fail when no file is provided."""
        url = reverse("file-import")
        response = auth_client.post(url, {"file_type": "csv"}, format="multipart")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_import_requires_file_type(self, auth_client):
        """Should fail when no file_type is provided."""
        url = reverse("file-import")
        response = auth_client.post(url, {}, format="multipart")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_import_unauthenticated(self, api_client):
        """Should reject unauthenticated import."""
        url = reverse("file-import")
        response = api_client.post(url, {}, format="multipart")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestImportTaskAPI:
    """Import task list and detail API tests."""

    def test_list_import_tasks(self, auth_client, import_task):
        """Should return user's import tasks."""
        url = reverse("import-tasks-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True

    def test_retrieve_import_task(self, auth_client, import_task):
        """Should return import task details."""
        url = reverse("import-tasks-detail", args=[import_task.id])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        # Retrieve returns raw serializer data
        assert str(response.data["id"]) == str(import_task.id)

    def test_list_filters_by_user(self, auth_client, import_task, analyst_user):
        """Should only return tasks created by current user."""
        # Create a task for another user
        ImportTask.objects.create(
            file="imports/test.csv", file_type="csv",
            created_by=analyst_user,
        )
        url = reverse("import-tasks-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        # List returns paginated envelope: response.data["data"] is a list of items
        results = response.data["data"]
        assert len(results) >= 1
        for item in results:
            assert item["created_by"] == auth_client.handler._force_user.id


class TestTemplateDownloadAPI:
    """Template download API tests."""

    def test_download_csv_template(self, auth_client):
        """Should return CSV template file."""
        url = reverse("download-template", args=["csv"])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response["Content-Type"] == "text/csv"

    def test_download_json_template(self, auth_client):
        """Should return JSON template."""
        url = reverse("download-template", args=["json"])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_download_unsupported_format(self, auth_client):
        """Should fail for unsupported format."""
        url = reverse("download-template", args=["txt"])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_download_template_unauthenticated(self, api_client):
        """Should reject unauthenticated template download."""
        url = reverse("download-template", args=["csv"])
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestParsers:
    """Unit tests for file parsers."""

    def test_parse_csv(self):
        """Should parse CSV content into dict list."""
        content = io.BytesIO(b"title,threat_type,severity\nTest,malware,high\n")
        result = parse_csv(content)
        assert len(result) == 1
        assert result[0]["title"] == "Test"
        assert result[0]["threat_type"] == "malware"

    def test_parse_csv_empty(self):
        """Should return empty list for empty CSV."""
        content = io.BytesIO(b"title,threat_type,severity\n")
        result = parse_csv(content)
        assert result == []

    def test_parse_csv_bom(self):
        """Should handle UTF-8 BOM in CSV."""
        content = io.BytesIO(b"\xef\xbb\xbftitle,threat_type\nTest,malware\n")
        result = parse_csv(content)
        assert len(result) == 1
        assert result[0]["title"] == "Test"

    def test_parse_json_list(self):
        """Should parse JSON list."""
        data = json.dumps([
            {"title": "Test", "threat_type": "malware", "severity": "high"}
        ])
        content = io.BytesIO(data.encode("utf-8"))
        result = parse_json(content)
        assert len(result) == 1
        assert result[0]["title"] == "Test"

    def test_parse_json_dict_with_data(self):
        """Should extract nested 'data' field from JSON object."""
        data = json.dumps({"data": [{"title": "Test", "threat_type": "malware"}]})
        content = io.BytesIO(data.encode("utf-8"))
        result = parse_json(content)
        assert len(result) == 1
        assert result[0]["title"] == "Test"

    def test_parse_json_dict_with_results(self):
        """Should extract nested 'results' field from JSON object."""
        data = json.dumps({"results": [{"title": "Test"}]})
        content = io.BytesIO(data.encode("utf-8"))
        result = parse_json(content)
        assert len(result) == 1

    def test_parse_json_empty(self):
        """Should return empty list for empty JSON."""
        data = json.dumps([])
        content = io.BytesIO(data.encode("utf-8"))
        result = parse_json(content)
        assert result == []

    def test_get_parser_returns_correct_parser(self):
        """Should return correct parser for each file type."""
        assert get_parser("csv") == parse_csv
        assert get_parser("json") == parse_json
        assert get_parser("xlsx") == parse_excel

    def test_get_parser_unsupported(self):
        """Should return None for unsupported type."""
        assert get_parser("txt") is None


# ─── Fixtures ──────────────────────────────────────────────────────────────


@pytest.fixture
def import_task(db, admin_user):
    """Create a sample import task."""
    return ImportTask.objects.create(
        file="imports/test.csv",
        file_type="csv",
        status="completed",
        total_rows=10,
        success_rows=8,
        failed_rows=2,
        created_by=admin_user,
    )
