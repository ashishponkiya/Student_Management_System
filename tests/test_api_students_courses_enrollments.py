"""API tests for students, courses, and enrollments."""

from django.urls import reverse

import pytest

from apps.courses.models import Course
from apps.enrollments.models import Enrollment
from apps.students.models import Student
from tests.factories import (
    CourseFactory,
    EnrollmentFactory,
    StudentFactory,
    UserFactory,
)


@pytest.mark.django_db
class TestStudentsAPI:
    def test_student_sees_and_edits_only_own_profile(
        self, student_client, student_profile, other_student
    ):
        list_resp = student_client.get(reverse("api:student-list"))
        assert list_resp.status_code == 200
        assert list_resp.data["count"] == 1
        assert list_resp.data["results"][0]["id"] == student_profile.id

        # Cannot view another student
        assert (
            student_client.get(
                reverse("api:student-detail", args=[other_student.id])
            ).status_code
            == 404
        )

        # Can edit own phone
        patch_resp = student_client.patch(
            reverse("api:student-detail", args=[student_profile.id]),
            {"phone": "+1-555-7777", "status": Student.Status.GRADUATED},
            format="json",
        )
        assert patch_resp.status_code == 200
        assert patch_resp.data["phone"] == "+1-555-7777"
        # Student cannot self-promote status
        assert patch_resp.data["status"] == Student.Status.ACTIVE

        # Cannot create or delete student profiles
        assert (
            student_client.post(
                reverse("api:student-list"), {}, format="json"
            ).status_code
            == 403
        )
        assert (
            student_client.delete(
                reverse("api:student-detail", args=[student_profile.id])
            ).status_code
            == 403
        )

    def test_staff_can_create_filter_search_and_soft_delete_student(self, staff_client):
        user = UserFactory()
        create_resp = staff_client.post(
            reverse("api:student-list"),
            {
                "user": user.id,
                "student_id": "stu8001",
                "name": "Zoe Test",
                "email": "zoe@example.com",
                "status": Student.Status.ACTIVE,
            },
            format="json",
        )
        assert create_resp.status_code == 201
        assert create_resp.data["student_id"] == "STU8001"
        sid = create_resp.data["id"]

        filter_resp = staff_client.get(
            reverse("api:student-list"), {"status": "ACTIVE"}
        )
        assert filter_resp.status_code == 200
        assert filter_resp.data["count"] >= 1

        search_resp = staff_client.get(reverse("api:student-list"), {"search": "Zoe"})
        assert search_resp.data["count"] == 1

        del_resp = staff_client.delete(reverse("api:student-detail", args=[sid]))
        assert del_resp.status_code == 204
        assert Student.objects.filter(pk=sid).exists() is False
        assert Student.all_objects.filter(pk=sid).exists() is True


@pytest.mark.django_db
class TestCoursesAPI:
    def test_student_can_read_courses_but_not_write(self, student_client):
        course = CourseFactory()
        assert student_client.get(reverse("api:course-list")).status_code == 200
        assert (
            student_client.get(
                reverse("api:course-detail", args=[course.id])
            ).status_code
            == 200
        )
        assert (
            student_client.post(
                reverse("api:course-list"),
                {"code": "NEW101", "title": "Hack", "credits": 3, "capacity": 10},
                format="json",
            ).status_code
            == 403
        )

    def test_staff_crud_and_soft_delete_course(self, staff_client, staff_user):
        resp = staff_client.post(
            reverse("api:course-list"),
            {
                "code": "PY101",
                "title": "Python Foundations",
                "credits": 4,
                "capacity": 2,
                "instructor": staff_user.id,
            },
            format="json",
        )
        assert resp.status_code == 201
        course_id = resp.data["id"]

        student = StudentFactory()
        enrollment = EnrollmentFactory(student=student, course_id=course_id)

        del_resp = staff_client.delete(reverse("api:course-detail", args=[course_id]))
        assert del_resp.status_code == 204
        assert Course.objects.filter(pk=course_id).exists() is False
        assert Enrollment.objects.filter(pk=enrollment.id).exists() is True

    def test_course_validation_rejects_student_as_instructor(
        self, staff_client, student_user
    ):
        resp = staff_client.post(
            reverse("api:course-list"),
            {
                "code": "BAD101",
                "title": "Invalid Instructor",
                "credits": 3,
                "capacity": 10,
                "instructor": student_user.id,
            },
            format="json",
        )
        assert resp.status_code == 400
        assert resp.data["code"] == "VALIDATION_ERROR"


@pytest.mark.django_db
class TestEnrollmentsAPI:
    def test_enroll_duplicate_and_capacity_errors(self, staff_client):
        course = CourseFactory(capacity=1)
        s1 = StudentFactory()
        s2 = StudentFactory()

        ok = staff_client.post(
            reverse("api:enrollment-list"),
            {"student": s1.id, "course": course.id},
            format="json",
        )
        assert ok.status_code == 201
        enrollment_id = ok.data["id"]

        dup = staff_client.post(
            reverse("api:enrollment-list"),
            {"student": s1.id, "course": course.id},
            format="json",
        )
        assert dup.status_code == 409
        assert dup.data["code"] == "DUPLICATE_ENROLLMENT"

        full = staff_client.post(
            reverse("api:enrollment-list"),
            {"student": s2.id, "course": course.id},
            format="json",
        )
        assert full.status_code == 400
        assert full.data["code"] == "COURSE_FULL"

        grade_resp = staff_client.patch(
            reverse("api:enrollment-detail", args=[enrollment_id]),
            {"grade": "A"},
            format="json",
        )
        assert grade_resp.status_code == 200
        assert grade_resp.data["grade"] == "A"

        del_resp = staff_client.delete(
            reverse("api:enrollment-detail", args=[enrollment_id])
        )
        assert del_resp.status_code == 204

    def test_student_sees_only_own_enrollments(
        self, student_client, student_profile, other_student
    ):
        own = EnrollmentFactory(student=student_profile)
        other = EnrollmentFactory(student=other_student)

        list_resp = student_client.get(reverse("api:enrollment-list"))
        assert list_resp.status_code == 200
        assert list_resp.data["count"] == 1
        assert list_resp.data["results"][0]["id"] == own.id

        assert (
            student_client.get(
                reverse("api:enrollment-detail", args=[other.id])
            ).status_code
            == 404
        )
        assert (
            student_client.post(
                reverse("api:enrollment-list"),
                {"student": student_profile.id, "course": other.course_id},
                format="json",
            ).status_code
            == 403
        )
