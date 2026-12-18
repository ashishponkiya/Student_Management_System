"""Django admin configuration for enrollments."""

from django.contrib import admin

from .models import Enrollment


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrolled_on", "grade", "created_at")
    list_filter = ("grade", "enrolled_on", "course")
    search_fields = (
        "student__student_id",
        "student__name",
        "course__code",
        "course__title",
    )
    readonly_fields = ("created_at", "updated_at")
