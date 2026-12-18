"""Shared pytest fixtures."""

import pytest
from rest_framework.test import APIClient

from tests.factories import AdminFactory, StaffFactory, StudentFactory, UserFactory


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return AdminFactory()


@pytest.fixture
def staff_user(db):
    return StaffFactory()


@pytest.fixture
def student_user(db):
    return UserFactory()


@pytest.fixture
def student_profile(db, student_user):
    return StudentFactory(user=student_user, email=student_user.email)


@pytest.fixture
def other_student(db):
    return StudentFactory()


@pytest.fixture
def admin_client(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def staff_client(api_client, staff_user):
    api_client.force_authenticate(user=staff_user)
    return api_client


@pytest.fixture
def student_client(api_client, student_user):
    api_client.force_authenticate(user=student_user)
    return api_client
