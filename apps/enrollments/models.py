"""Enrollment model linking students and courses."""

from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Enrollment(TimeStampedModel):
    """Represents a student's enrollment in a course."""

    class Grade(models.TextChoices):
        A_PLUS = "A+", "A+"
        A = "A", "A"
        A_MINUS = "A-", "A-"
        B_PLUS = "B+", "B+"
        B = "B", "B"
        B_MINUS = "B-", "B-"
        C_PLUS = "C+", "C+"
        C = "C", "C"
        C_MINUS = "C-", "C-"
        D = "D", "D"
        F = "F", "F"
        I = "I", "Incomplete"  # noqa: E741
        P = "P", "Pass"

    student = models.ForeignKey(
        "students.Student",
        on_delete=models.PROTECT,
        related_name="enrollments",
    )
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="enrollments",
    )
    enrolled_on = models.DateField(default=timezone.localdate, db_index=True)
    grade = models.CharField(
        max_length=5,
        choices=Grade.choices,
        blank=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-enrolled_on", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "course"],
                name="unique_student_course_enrollment",
            )
        ]
        indexes = [
            models.Index(fields=["student", "enrolled_on"]),
            models.Index(fields=["course", "enrolled_on"]),
        ]

    def __str__(self):
        return f"{self.student.student_id} -> {self.course.code}"
