"""URL routes for the server-rendered web UI."""

from django.urls import path

from . import web_views

urlpatterns = [
    path("", web_views.dashboard_view, name="dashboard"),
    path("login/", web_views.login_view, name="login"),
    path("logout/", web_views.logout_view, name="logout"),
    path("students/", web_views.student_list_view, name="student-list"),
    path("students/<int:pk>/", web_views.student_detail_view, name="student-detail"),
    path("courses/", web_views.course_list_view, name="course-list"),
    path("courses/<int:pk>/", web_views.course_detail_view, name="course-detail"),
    path("enrollments/", web_views.enrollment_view, name="enrollment-list"),
]
