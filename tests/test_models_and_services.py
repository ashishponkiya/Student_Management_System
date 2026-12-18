"""Unit tests for models and service-layer business rules."""

import json
import logging

from django.core.exceptions import ValidationError
from django.core.management import call_command

import pytest

from apps.accounts.models import User
from apps.accounts.services import create_user, update_user_role
from apps.core.exceptions import (
    CourseDeletedError,
    CourseFullError,
    DuplicateEnrollmentError,
    StudentDeletedError,
)
from apps.core.logging import JsonFormatter
from apps.courses.models import Course
from apps.courses.services import create_course, soft_delete_course, update_course
from apps.enrollments.models import Enrollment
from apps.enrollments.services import assign_grade, drop_enrollment, enroll_student
from apps.students.models import Student
from apps.students.services import (
    create_student,
    soft_delete_student,
    update_student,
)
from tests.factories import (
    AdminFactory,
    CourseFactory,
    StaffFactory,
    StudentFactory,
    UserFactory,
)


@pytest.mark.django_db
class TestAccountServices:
    def test_create_user_and_role_properties(self):
        user = create_user(
            username="new_staff",
            password="StrongPassword123!",
            email="staff@example.com",
            role=User.Role.STAFF,
        )
        assert user.is_staff is True
        assert user.is_staff_member is True
        assert user.is_admin is False
        assert user.is_student is False
        assert str(user) == "new_staff (STAFF)"

    def test_update_user_role(self):
        admin = AdminFactory()
        user = UserFactory(role=User.Role.STUDENT)
        updated = update_user_role(user=user, role=User.Role.ADMIN, actor=admin)
        assert updated.role == User.Role.ADMIN
        assert updated.is_staff is True
        assert updated.is_admin is True


@pytest.mark.django_db
class TestStudentServices:
    def test_create_update_and_soft_delete_student(self):
        user = UserFactory()
        student = create_student(
            user=user,
            student_id="STU9001",
            name="Alice Wonder",
            email="alice@example.com",
        )
        assert str(student) == "STU9001 - Alice Wonder"

        update_student(student=student, phone="+1-555-9999", ignored="nope")
        student.refresh_from_db()
        assert student.phone == "+1-555-9999"

        soft_delete_student(student=student, actor=user)
        assert Student.objects.filter(pk=student.pk).exists() is False
        assert Student.all_objects.filter(pk=student.pk).exists() is True
        student.restore()
        assert Student.objects.filter(pk=student.pk).exists() is True


@pytest.mark.django_db
class TestCourseServices:
    def test_create_update_and_soft_delete_preserves_enrollments(self):
        staff = StaffFactory()
        course = create_course(
            code=" cs500 ",
            title="Advanced Systems",
            credits=4,
            capacity=2,
            instructor=staff,
        )
        assert course.code == "CS500"
        assert str(course) == "CS500 - Advanced Systems"
        assert course.available_seats == 2
        assert course.is_full is False

        update_course(course=course, title="Distributed Systems II")
        course.refresh_from_db()
        assert course.title == "Distributed Systems II"

        student = StudentFactory()
        enrollment = enroll_student(student=student, course=course, actor=staff)
        assert course.enrolled_count == 1

        soft_delete_course(course=course, actor=staff)
        assert Course.objects.filter(pk=course.pk).exists() is False
        assert Course.all_objects.filter(pk=course.pk).exists() is True
        assert Enrollment.objects.filter(pk=enrollment.pk).exists() is True

    def test_course_credit_validation(self):
        course = CourseFactory.build(credits=15)
        with pytest.raises(ValidationError):
            course.full_clean()


@pytest.mark.django_db
class TestEnrollmentServices:
    def test_enroll_assign_grade_and_drop(self):
        staff = StaffFactory()
        student = StudentFactory()
        course = CourseFactory(capacity=2)

        enrollment = enroll_student(student=student, course=course, actor=staff)
        assert str(enrollment) == f"{student.student_id} -> {course.code}"

        assign_grade(enrollment=enrollment, grade="A+", actor=staff)
        enrollment.refresh_from_db()
        assert enrollment.grade == "A+"

        drop_enrollment(enrollment=enrollment, actor=staff)
        assert Enrollment.objects.filter(pk=enrollment.pk).exists() is False

    def test_duplicate_enrollment_rejected(self):
        student = StudentFactory()
        course = CourseFactory(capacity=5)
        enroll_student(student=student, course=course)

        with pytest.raises(DuplicateEnrollmentError):
            enroll_student(student=student, course=course)

    def test_course_capacity_enforced(self):
        course = CourseFactory(capacity=1)
        s1 = StudentFactory()
        s2 = StudentFactory()
        enroll_student(student=s1, course=course)
        assert course.is_full is True

        with pytest.raises(CourseFullError):
            enroll_student(student=s2, course=course)

    def test_cannot_enroll_in_deleted_course(self):
        course = CourseFactory()
        course.delete()
        student = StudentFactory()

        with pytest.raises(CourseDeletedError):
            enroll_student(student=student, course=course)

    def test_cannot_enroll_deleted_student(self):
        student = StudentFactory()
        student.delete()
        course = CourseFactory()

        with pytest.raises(StudentDeletedError):
            enroll_student(student=student, course=course)


@pytest.mark.django_db
class TestManagementCommandsAndLogging:
    def test_seed_demo_data_is_idempotent(self):
        call_command("seed_demo_data")
        assert User.objects.filter(role=User.Role.ADMIN).count() == 1
        assert User.objects.filter(role=User.Role.STAFF).count() == 2
        assert Student.objects.count() == 20
        assert Course.objects.count() == 10
        first_enrollment_count = Enrollment.objects.count()
        assert first_enrollment_count > 0

        call_command("seed_demo_data")
        assert Enrollment.objects.count() == first_enrollment_count

    def test_ensure_superuser_env_vars(self, monkeypatch):
        monkeypatch.setenv("DJANGO_SUPERUSER_USERNAME", "bootadmin")
        monkeypatch.setenv("DJANGO_SUPERUSER_EMAIL", "boot@example.com")
        monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", "BootPass123!")
        call_command("ensure_superuser")
        assert User.objects.filter(username="bootadmin", role=User.Role.ADMIN).exists()

    def test_json_formatter_outputs_valid_json(self):
        formatter = JsonFormatter()
        record = logging.LogRecord(
            name="apps.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="hello",
            args=(),
            exc_info=None,
        )
        record.event = "test_event"
        parsed = json.loads(formatter.format(record))
        assert parsed["message"] == "hello"
        assert parsed["event"] == "test_event"
