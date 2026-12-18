"""Django admin configuration for students."""

from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "student_id",
        "name",
        "email",
        "status",
        "enrollment_date",
        "is_deleted",
    )
    list_filter = ("status", "is_deleted", "enrollment_date")
    search_fields = ("student_id", "name", "email", "phone")
    readonly_fields = ("created_at", "updated_at", "deleted_at")

    def get_queryset(self, request):
        return Student.all_objects.all()
