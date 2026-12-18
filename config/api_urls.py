"""Versioned REST API URL configuration (/api/v1/)."""

from django.urls import include, path

from rest_framework.routers import DefaultRouter

from apps.accounts.views import (
    MeView,
    RegisterView,
    TaggedTokenRefreshView,
    TaggedTokenVerifyView,
    ThrottledTokenObtainPairView,
    UserViewSet,
)
from apps.courses.views import CourseViewSet
from apps.enrollments.views import EnrollmentViewSet
from apps.students.views import StudentViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("students", StudentViewSet, basename="student")
router.register("courses", CourseViewSet, basename="course")
router.register("enrollments", EnrollmentViewSet, basename="enrollment")

urlpatterns = [
    path(
        "auth/token/",
        ThrottledTokenObtainPairView.as_view(),
        name="token-obtain-pair",
    ),
    path(
        "auth/token/refresh/",
        TaggedTokenRefreshView.as_view(),
        name="token-refresh",
    ),
    path(
        "auth/token/verify/",
        TaggedTokenVerifyView.as_view(),
        name="token-verify",
    ),
    path("auth/register/", RegisterView.as_view(), name="api-register"),
    path("auth/me/", MeView.as_view(), name="api-me"),
    path("", include(router.urls)),
]
