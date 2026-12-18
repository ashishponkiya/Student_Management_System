"""Tests for the web UI pages, health check, and OpenAPI schema."""

from django.urls import reverse

import pytest

from tests.factories import CourseFactory, EnrollmentFactory, StudentFactory


@pytest.mark.django_db
class TestWebUIAndSchema:
    def test_health_endpoint(self, client):
        resp = client.get(reverse("health"))
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}

    def test_openapi_schema_generates_without_errors(self, client):
        resp = client.get(reverse("schema"))
        assert resp.status_code == 200
        assert b"Student Management System API" in resp.content

    def test_swagger_docs_page_loads(self, client):
        resp = client.get(reverse("swagger-ui"))
        assert resp.status_code == 200

    def test_login_and_dashboard_pages(self, client, staff_user):
        # Anonymous redirects to login
        assert client.get(reverse("dashboard")).status_code == 302
        assert client.get(reverse("login")).status_code == 200

        client.force_login(staff_user)
        student = StudentFactory()
        course = CourseFactory()
        enrollment = EnrollmentFactory(student=student, course=course)

        assert client.get(reverse("dashboard")).status_code == 200
        assert client.get(reverse("student-list")).status_code == 200
        assert (
            client.get(reverse("student-detail", args=[student.pk])).status_code == 200
        )
        assert client.get(reverse("course-list")).status_code == 200
        assert client.get(reverse("course-detail", args=[course.pk])).status_code == 200
        assert client.get(reverse("enrollment-list")).status_code == 200

        # Duplicate enrollment post shows error message gracefully
        dup_resp = client.post(
            reverse("enrollment-list"),
            {"action": "enroll", "student": student.pk, "course": course.pk},
            follow=True,
        )
        assert dup_resp.status_code == 200
        assert b"already enrolled" in dup_resp.content

        # Drop enrollment
        drop_resp = client.post(
            reverse("enrollment-list"),
            {"action": "drop", "enrollment_id": enrollment.pk},
            follow=True,
        )
        assert drop_resp.status_code == 200
        assert b"removed" in drop_resp.content

    def test_student_cannot_view_other_student_web_page(
        self, client, student_user, other_student
    ):
        client.force_login(student_user)
        assert (
            client.get(reverse("student-detail", args=[other_student.pk])).status_code
            == 403
        )
