"""API viewset for enrollments."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.core.permissions import IsAdminOrStaff, IsEnrollmentOwnerOrStaff
from apps.enrollments.models import Enrollment
from apps.enrollments.services import drop_enrollment

from .serializers import EnrollmentSerializer


@extend_schema_view(
    list=extend_schema(tags=["Enrollments"]),
    retrieve=extend_schema(tags=["Enrollments"]),
    create=extend_schema(tags=["Enrollments"]),
    update=extend_schema(tags=["Enrollments"]),
    partial_update=extend_schema(tags=["Enrollments"]),
    destroy=extend_schema(tags=["Enrollments"]),
)
class EnrollmentViewSet(viewsets.ModelViewSet):
    """CRUD API for enrollments enforcing uniqueness, capacity, and RBAC."""

    serializer_class = EnrollmentSerializer
    filterset_fields = ["course", "student", "grade"]
    search_fields = [
        "student__student_id",
        "student__name",
        "course__code",
        "course__title",
    ]
    ordering_fields = ["enrolled_on", "created_at", "grade"]
    ordering = ["-enrolled_on", "-created_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Enrollment.objects.none()
        qs = Enrollment.objects.select_related("student", "course")
        user = self.request.user
        if user.is_admin or user.is_staff_member or user.is_superuser:
            return qs
        return qs.filter(student__user=user)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAdminOrStaff()]
        return [IsEnrollmentOwnerOrStaff()]

    def perform_destroy(self, instance):
        drop_enrollment(enrollment=instance, actor=self.request.user)
