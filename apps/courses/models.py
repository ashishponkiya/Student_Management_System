"""Course model with capacity, instructor, timestamps, and soft-delete."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.models import SoftDeleteModel


class Course(SoftDeleteModel):
    """Represents a course that students can enroll in."""

    code = models.CharField(max_length=20, unique=True, db_index=True)
    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField(blank=True)
    credits = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        db_index=True,
    )
    capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        default=30,
    )
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instructed_courses",
        limit_choices_to={"role__in": ["STAFF", "ADMIN"]},
    )

    class Meta:
        ordering = ["code"]
        indexes = [
            models.Index(fields=["is_deleted", "code"]),
            models.Index(fields=["instructor"]),
        ]

    def __str__(self):
        return f"{self.code} - {self.title}"

    @property
    def enrolled_count(self) -> int:
        return self.enrollments.count()

    @property
    def available_seats(self) -> int:
        return max(self.capacity - self.enrolled_count, 0)

    @property
    def is_full(self) -> bool:
        return self.enrolled_count >= self.capacity
