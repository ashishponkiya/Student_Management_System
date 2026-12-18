"""API viewset for students."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.core.permissions import IsAdminOrStaff, IsStudentOwnerOrStaff
from apps.students.models import Student
from apps.students.services import soft_delete_student

from .serializers import StudentSerializer


@extend_schema_view(
    list=extend_schema(tags=["Students"]),
    retrieve=extend_schema(tags=["Students"]),
    create=extend_schema(tags=["Students"]),
    update=extend_schema(tags=["Students"]),
    partial_update=extend_schema(tags=["Students"]),
    destroy=extend_schema(tags=["Students"]),
)
class StudentViewSet(viewsets.ModelViewSet):
    """CRUD API for student profiles with RBAC and soft-delete."""

    serializer_class = StudentSerializer
    filterset_fields = ["status", "enrollment_date"]
    search_fields = ["student_id", "name", "email", "phone"]
    ordering_fields = ["created_at", "name", "student_id", "enrollment_date"]
    ordering = ["-created_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Student.objects.none()
        qs = Student.objects.select_related("user")
        user = self.request.user
        if user.is_admin or user.is_staff_member or user.is_superuser:
            return qs
        return qs.filter(user=user)

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            return [IsAdminOrStaff()]
        return [IsStudentOwnerOrStaff()]

    def perform_destroy(self, instance):
        soft_delete_student(student=instance, actor=self.request.user)
