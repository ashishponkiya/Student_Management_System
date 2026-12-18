"""Role-based DRF permission classes."""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdmin(BasePermission):
    """Allows access only to authenticated ADMIN users."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_admin or request.user.is_superuser)
        )


class IsAdminOrStaff(BasePermission):
    """Allows access only to ADMIN or STAFF users."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_admin
                or request.user.is_staff_member
                or request.user.is_superuser
            )
        )


class IsAdminOrStaffOrReadOnly(BasePermission):
    """Allows read access to any authenticated user, writes to ADMIN/STAFF."""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user.is_admin
            or request.user.is_staff_member
            or request.user.is_superuser
        )


class IsStudentOwnerOrStaff(BasePermission):
    """Students can view/edit only their own Student profile; staff/admin manage all."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if (
            request.user.is_admin
            or request.user.is_staff_member
            or request.user.is_superuser
        ):
            return True
        return obj.user_id == request.user.id


class IsEnrollmentOwnerOrStaff(BasePermission):
    """Students can view only their own enrollments; staff/admin manage all."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if (
            request.user.is_admin
            or request.user.is_staff_member
            or request.user.is_superuser
        ):
            return True
        return obj.student.user_id == request.user.id
