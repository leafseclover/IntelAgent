"""Tests for users app - authentication and user management APIs."""
import pytest
from django.urls import reverse
from rest_framework import status
from apps.users.models import User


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
        assert response.status_code == status.HTTP_403_FORBIDDEN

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
