"""Business logic for course management."""

import logging

from django.contrib.auth import get_user_model
from django.db import transaction

from .models import Course

User = get_user_model()
logger = logging.getLogger("apps.courses.services")


@transaction.atomic
def create_course(
    *,
    code: str,
    title: str,
    credits: int,
    capacity: int = 30,
    description: str = "",
    instructor: User | None = None,
) -> Course:
    """Create a new course."""
    course = Course.objects.create(
        code=code.upper().strip(),
        title=title.strip(),
        description=description.strip(),
        credits=credits,
        capacity=capacity,
        instructor=instructor,
    )
    logger.info(
        "course_created",
        extra={
            "event": "course_created",
            "course_code": course.code,
            "capacity": course.capacity,
        },
    )
    return course


@transaction.atomic
def update_course(*, course: Course, **fields) -> Course:
    """Update allowed fields on a course."""
    allowed_fields = {"title", "description", "credits", "capacity", "instructor"}
    updated = []
    for field, value in fields.items():
        if field in allowed_fields:
            setattr(course, field, value)
            updated.append(field)
    if updated:
        updated.append("updated_at")
        course.save(update_fields=updated)
        logger.info(
            "course_updated",
            extra={
                "event": "course_updated",
                "course_code": course.code,
                "fields": updated,
            },
        )
    return course


@transaction.atomic
def soft_delete_course(*, course: Course, actor: User | None = None) -> Course:
    """Soft-delete a course without removing enrollment history."""
    enrollment_history_count = course.enrollments.count()
    course.delete()
    logger.info(
        "course_soft_deleted",
        extra={
            "event": "course_soft_deleted",
            "course_code": course.code,
            "enrollment_history_preserved": enrollment_history_count,
            "actor_id": actor.pk if actor else None,
        },
    )
    return course
