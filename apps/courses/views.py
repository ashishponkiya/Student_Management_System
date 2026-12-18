"""API viewset for courses."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.core.permissions import IsAdminOrStaffOrReadOnly
from apps.courses.models import Course
from apps.courses.services import soft_delete_course

from .serializers import CourseSerializer


@extend_schema_view(
    list=extend_schema(tags=["Courses"]),
    retrieve=extend_schema(tags=["Courses"]),
    create=extend_schema(tags=["Courses"]),
    update=extend_schema(tags=["Courses"]),
    partial_update=extend_schema(tags=["Courses"]),
    destroy=extend_schema(tags=["Courses"]),
)
class CourseViewSet(viewsets.ModelViewSet):
    """CRUD API for courses; DELETE soft-deletes while keeping enrollment history."""

    queryset = Course.objects.select_related("instructor").all()
    serializer_class = CourseSerializer
    permission_classes = [IsAdminOrStaffOrReadOnly]
    filterset_fields = ["credits", "instructor"]
    search_fields = ["code", "title", "description"]
    ordering_fields = ["code", "title", "credits", "capacity", "created_at"]
    ordering = ["code"]

    def perform_destroy(self, instance):
        soft_delete_course(course=instance, actor=self.request.user)
