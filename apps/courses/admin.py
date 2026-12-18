"""Django admin configuration for courses."""

from django.contrib import admin

from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "title",
        "credits",
        "capacity",
        "instructor",
        "is_deleted",
    )
    list_filter = ("credits", "is_deleted", "instructor")
    search_fields = ("code", "title", "description")
    readonly_fields = ("created_at", "updated_at", "deleted_at")

    def get_queryset(self, request):
        return Course.all_objects.all()
