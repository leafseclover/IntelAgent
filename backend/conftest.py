"""Pytest configuration for Django tests."""
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing."""
    return User.objects.create_superuser(
        username="admin", email="admin@test.com", password="admin123456"
    )


@pytest.fixture
def analyst_user(db):
    """Create a regular analyst user."""
    return User.objects.create_user(
        username="analyst", email="analyst@test.com", password="analyst123456"
    )


@pytest.fixture
def viewer_user(db):
    """Create a read-only viewer user."""
    return User.objects.create_user(
        username="viewer", email="viewer@test.com", password="viewer123456"
    )


@pytest.fixture
def api_client():
    """Return an API client."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def auth_client(api_client, admin_user):
    """Return an authenticated API client."""
    api_client.force_authenticate(user=admin_user)
    return api_client
