"""Business logic for course enrollments and grading."""

import logging
from datetime import date

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import (
    CourseDeletedError,
    CourseFullError,
    DuplicateEnrollmentError,
    StudentDeletedError,
)
from apps.courses.models import Course
from apps.students.models import Student

from .models import Enrollment

User = get_user_model()
logger = logging.getLogger("apps.enrollments.services")


@transaction.atomic
def enroll_student(
    *,
    student: Student,
    course: Course,
    enrolled_on: date | None = None,
    actor: User | None = None,
) -> Enrollment:
    """Enroll a student in a course while enforcing business rules.

    Rules enforced:
    - Neither the student nor the course may be soft-deleted.
    - A student cannot enroll in the same course twice.
    - Enrollment is rejected when the course is at capacity.
    """
    locked_course = Course.all_objects.select_for_update().get(pk=course.pk)
    locked_student = Student.all_objects.get(pk=student.pk)

    if locked_student.is_deleted:
        raise StudentDeletedError(
            details={"student_id": locked_student.student_id},
        )

    if locked_course.is_deleted:
        raise CourseDeletedError(
            details={"course_code": locked_course.code},
        )

    if Enrollment.objects.filter(
        student=locked_student, course=locked_course
    ).exists():
        logger.warning(
            "enrollment_rejected_duplicate",
            extra={
                "event": "enrollment_rejected_duplicate",
                "student_id": locked_student.student_id,
                "course_code": locked_course.code,
                "actor_id": actor.pk if actor else None,
            },
        )
        raise DuplicateEnrollmentError(
            details={
                "student_id": locked_student.student_id,
                "course_code": locked_course.code,
            }
        )

    current_count = Enrollment.objects.filter(course=locked_course).count()
    if current_count >= locked_course.capacity:
        logger.warning(
            "enrollment_rejected_capacity",
            extra={
                "event": "enrollment_rejected_capacity",
                "student_id": locked_student.student_id,
                "course_code": locked_course.code,
                "capacity": locked_course.capacity,
                "enrolled_count": current_count,
                "actor_id": actor.pk if actor else None,
            },
        )
        raise CourseFullError(
            details={
                "course_code": locked_course.code,
                "capacity": locked_course.capacity,
                "enrolled_count": current_count,
            }
        )

    enrollment = Enrollment.objects.create(
        student=locked_student,
        course=locked_course,
        enrolled_on=enrolled_on or timezone.localdate(),
    )
    logger.info(
        "enrollment_created",
        extra={
            "event": "enrollment_created",
            "enrollment_id": enrollment.pk,
            "student_id": locked_student.student_id,
            "course_code": locked_course.code,
            "actor_id": actor.pk if actor else None,
        },
    )
    return enrollment


@transaction.atomic
def assign_grade(
    *,
    enrollment: Enrollment,
    grade: str,
    actor: User | None = None,
) -> Enrollment:
    """Assign or update a grade on an enrollment."""
    old_grade = enrollment.grade
    enrollment.grade = grade
    enrollment.save(update_fields=["grade", "updated_at"])
    logger.info(
        "enrollment_grade_updated",
        extra={
            "event": "enrollment_grade_updated",
            "enrollment_id": enrollment.pk,
            "student_id": enrollment.student.student_id,
            "course_code": enrollment.course.code,
            "old_grade": old_grade,
            "new_grade": grade,
            "actor_id": actor.pk if actor else None,
        },
    )
    return enrollment


@transaction.atomic
def drop_enrollment(
    *,
    enrollment: Enrollment,
    actor: User | None = None,
) -> None:
    """Remove an enrollment record."""
    enrollment_id = enrollment.pk
    student_id = enrollment.student.student_id
    course_code = enrollment.course.code
    enrollment.delete()
    logger.info(
        "enrollment_dropped",
        extra={
            "event": "enrollment_dropped",
            "enrollment_id": enrollment_id,
            "student_id": student_id,
            "course_code": course_code,
            "actor_id": actor.pk if actor else None,
        },
    )
