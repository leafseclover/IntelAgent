"""Tests for users app - authentication and user management APIs."""
import pytest
from django.urls import reverse
from rest_framework import status
from apps.users.models import User, Role, AuditLog


class TestAuth:
    """Authentication API tests."""

    def test_login_success(self, api_client, analyst_user):
        url = reverse("auth-login")
        data = {"username": "analyst", "password": "analyst123456"}
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True
        assert "access_token" in response.data["data"]
        assert "refresh_token" in response.data["data"]

    def test_login_failure_wrong_password(self, api_client, analyst_user):
        url = reverse("auth-login")
        data = {"username": "analyst", "password": "wrongpassword"}
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["success"] is False

    def test_login_failure_disabled_user(self, api_client, analyst_user):
        analyst_user.is_active = False
        analyst_user.save()
        url = reverse("auth-login")
        data = {"username": "analyst", "password": "analyst123456"}
        response = api_client.post(url, data, format="json")
        # Django authenticate() returns None for inactive users -> 401
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_me_endpoint(self, auth_client, admin_user):
        url = reverse("auth-me")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["username"] == admin_user.username

    def test_me_unauthenticated(self, api_client):
        url = reverse("auth-me")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestUserManagement:
    """User CRUD API tests."""

    def test_list_users(self, auth_client, analyst_user):
        url = reverse("users-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True
        assert len(response.data["data"]) >= 1

    def test_create_user(self, auth_client):
        url = reverse("users-list")
        data = {
            "username": "newuser",
            "password": "password123!",
            "email": "new@test.com",
        }
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(username="newuser").exists()

    def test_delete_user(self, auth_client, analyst_user):
        url = reverse("users-detail", args=[analyst_user.id])
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not User.objects.filter(id=analyst_user.id).exists()

    def test_non_admin_cannot_list_users(self, api_client, analyst_user):
        api_client.force_authenticate(user=analyst_user)
        url = reverse("users-list")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestRoleManagement:
    """Role CRUD API tests."""

    def test_list_roles(self, auth_client):
        url = reverse("roles-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True


class TestRoleManagementExtended:
    """Extended role CRUD and permission API tests."""

    def test_create_role(self, auth_client):
        """Should create a new role."""
        url = reverse("roles-list")
        data = {"name": "analyst_role", "description": "Threat analyst"}
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert Role.objects.filter(name="analyst_role").exists()

    def test_create_role_duplicate_name(self, auth_client, sample_role):
        """Should fail when creating role with duplicate name."""
        url = reverse("roles-list")
        data = {"name": "test_role"}
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_retrieve_role(self, auth_client, sample_role):
        """Should return role details by ID."""
        url = reverse("roles-detail", args=[sample_role.id])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        # ModelViewSet retrieve returns raw DRF data, not envelope-wrapped
        assert response.data["name"] == sample_role.name

    def test_update_role(self, auth_client, sample_role):
        """Should update an existing role."""
        url = reverse("roles-detail", args=[sample_role.id])
        response = auth_client.patch(url, {"description": "Updated desc"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        sample_role.refresh_from_db()
        assert sample_role.description == "Updated desc"

    def test_delete_role(self, auth_client, sample_role):
        """Should delete a role."""
        url = reverse("roles-detail", args=[sample_role.id])
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Role.objects.count() == 0

    def test_cannot_delete_system_role(self, auth_client):
        """Should prevent deletion of system roles."""
        role = Role.objects.create(name="system_admin", is_system=True)
        url = reverse("roles-detail", args=[role.id])
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_non_admin_cannot_create_role(self, api_client, analyst_user):
        """Should reject non-admin role creation."""
        api_client.force_authenticate(user=analyst_user)
        url = reverse("roles-list")
        response = api_client.post(url, {"name": "hacker"}, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestAuditLogAPI:
    """Audit log (read-only) API tests."""

    def test_list_audit_logs(self, auth_client):
        """Should return paginated audit logs."""
        url = reverse("audit-logs-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["success"] is True

    def test_list_audit_logs_with_filter(self, auth_client, audit_log_entry):
        """Should filter audit logs by action."""
        url = reverse("audit-logs-list")
        response = auth_client.get(url, {"action": "login"})
        assert response.status_code == status.HTTP_200_OK

    def test_retrieve_audit_log(self, auth_client, audit_log_entry):
        """Should return audit log detail by ID."""
        url = reverse("audit-logs-detail", args=[audit_log_entry.id])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        # ReadOnlyModelViewSet retrieve returns raw DRF data
        assert response.data["action"] == "login"

    def test_audit_log_readonly(self, auth_client):
        """Should not allow creating audit log entries via API."""
        url = reverse("audit-logs-list")
        response = auth_client.post(url, {"action": "create", "module": "test"}, format="json")
        assert response.status_code in (status.HTTP_403_FORBIDDEN, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_non_admin_cannot_view_audit_logs(self, api_client, analyst_user):
        """Should reject non-admin audit log access."""
        api_client.force_authenticate(user=analyst_user)
        url = reverse("audit-logs-list")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN


# ─── Additional Fixtures ────────────────────────────────────────────────────


@pytest.fixture
def sample_role(db):
    """Create a sample role."""
    return Role.objects.create(name="test_role", description="Test role")


@pytest.fixture
def audit_log_entry(db, admin_user):
    """Create a sample audit log entry."""
    return AuditLog.objects.create(
        user=admin_user,
        action="login",
        module="auth",
        ip_address="127.0.0.1",
    )
