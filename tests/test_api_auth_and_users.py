"""API tests for authentication and admin-only user management."""

from django.urls import reverse

import pytest

from apps.accounts.models import User
from tests.factories import UserFactory


@pytest.mark.django_db
class TestAuthAPI:
    def test_register_and_obtain_jwt_token(self, api_client):
        reg_url = reverse("api:api-register")
        resp = api_client.post(
            reg_url,
            {
                "username": "jwtstudent",
                "email": "jwtstudent@example.com",
                "first_name": "JWT",
                "last_name": "Student",
                "password": "ComplexPassword123!",
                "password_confirm": "ComplexPassword123!",
            },
            format="json",
        )
        assert resp.status_code == 201
        assert resp.data["role"] == User.Role.STUDENT

        token_url = reverse("api:token-obtain-pair")
        token_resp = api_client.post(
            token_url,
            {"username": "jwtstudent", "password": "ComplexPassword123!"},
            format="json",
        )
        assert token_resp.status_code == 200
        access = token_resp.data["access"]

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        me_resp = api_client.get(reverse("api:api-me"))
        assert me_resp.status_code == 200
        assert me_resp.data["username"] == "jwtstudent"

    def test_register_password_mismatch_returns_normalized_error(self, api_client):
        resp = api_client.post(
            reverse("api:api-register"),
            {
                "username": "baduser",
                "email": "bad@example.com",
                "password": "ComplexPassword123!",
                "password_confirm": "DifferentPass456!",
            },
            format="json",
        )
        assert resp.status_code == 400
        assert set(resp.data.keys()) == {"code", "message", "details"}
        assert resp.data["code"] == "VALIDATION_ERROR"

    def test_me_requires_authentication(self, api_client):
        resp = api_client.get(reverse("api:api-me"))
        assert resp.status_code == 401
        assert resp.data["code"] == "AUTHENTICATION_FAILED"


@pytest.mark.django_db
class TestUsersAPI:
    def test_admin_can_crud_users(self, admin_client):
        list_url = reverse("api:user-list")
        create_resp = admin_client.post(
            list_url,
            {
                "username": "createdstaff",
                "email": "createdstaff@example.com",
                "role": User.Role.STAFF,
                "password": "ComplexPassword123!",
            },
            format="json",
        )
        assert create_resp.status_code == 201
        user_id = create_resp.data["id"]

        patch_resp = admin_client.patch(
            reverse("api:user-detail", args=[user_id]),
            {"role": User.Role.ADMIN},
            format="json",
        )
        assert patch_resp.status_code == 200
        assert patch_resp.data["role"] == User.Role.ADMIN

        list_resp = admin_client.get(list_url)
        assert list_resp.status_code == 200
        assert list_resp.data["count"] >= 2

    def test_staff_and_student_cannot_access_users_api(
        self, staff_client, student_user
    ):
        assert staff_client.get(reverse("api:user-list")).status_code == 403

        staff_client.force_authenticate(user=student_user)
        assert staff_client.get(reverse("api:user-list")).status_code == 403

    def test_unauthenticated_cannot_access_users_api(self, api_client):
        UserFactory()
        assert api_client.get(reverse("api:user-list")).status_code == 401
