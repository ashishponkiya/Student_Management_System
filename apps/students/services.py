"""Business logic for student management."""

import logging
from datetime import date

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from .models import Student

User = get_user_model()
logger = logging.getLogger("apps.students.services")


@transaction.atomic
def create_student(
    *,
    user: User,
    student_id: str,
    name: str,
    email: str,
    date_of_birth: date | None = None,
    phone: str = "",
    enrollment_date: date | None = None,
    status: str = Student.Status.ACTIVE,
) -> Student:
    """Create a Student profile linked to an existing User."""
    student = Student.objects.create(
        user=user,
        student_id=student_id,
        name=name,
        email=email,
        date_of_birth=date_of_birth,
        phone=phone,
        enrollment_date=enrollment_date or timezone.localdate(),
        status=status,
    )
    logger.info(
        "student_created",
        extra={
            "event": "student_created",
            "student_id": student.student_id,
            "user_id": user.pk,
        },
    )
    return student


@transaction.atomic
def update_student(*, student: Student, **fields) -> Student:
    """Update allowed fields on a Student profile."""
    allowed_fields = {
        "name",
        "email",
        "date_of_birth",
        "phone",
        "enrollment_date",
        "status",
    }
    updated = []
    for field, value in fields.items():
        if field in allowed_fields:
            setattr(student, field, value)
            updated.append(field)
    if updated:
        updated.append("updated_at")
        student.save(update_fields=updated)
        logger.info(
            "student_updated",
            extra={
                "event": "student_updated",
                "student_id": student.student_id,
                "fields": updated,
            },
        )
    return student


@transaction.atomic
def soft_delete_student(*, student: Student, actor: User | None = None) -> Student:
    """Soft-delete a student while preserving historical enrollment records."""
    student.delete()
    logger.info(
        "student_soft_deleted",
        extra={
            "event": "student_soft_deleted",
            "student_id": student.student_id,
            "actor_id": actor.pk if actor else None,
        },
    )
    return student
