"""Server-rendered Django views for the minimal, responsive web UI."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.exceptions import BusinessRuleError
from apps.courses.models import Course
from apps.enrollments.models import Enrollment
from apps.enrollments.services import drop_enrollment, enroll_student
from apps.students.models import Student


def _is_staff_or_admin(user) -> bool:
    return bool(user.is_admin or user.is_staff_member or user.is_superuser)


def login_view(request):
    """Render and process user login."""
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.username}!")
        next_url = request.GET.get("next") or "dashboard"
        return redirect(next_url)

    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout_view(request):
    """Log out the current user."""
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("login")


@login_required
def dashboard_view(request):
    """Role-aware summary dashboard."""
    user = request.user
    is_staff = _is_staff_or_admin(user)

    context = {
        "is_staff": is_staff,
        "course_count": Course.objects.count(),
    }
    if is_staff:
        context.update(
            {
                "student_count": Student.objects.count(),
                "active_student_count": Student.objects.filter(
                    status=Student.Status.ACTIVE
                ).count(),
                "enrollment_count": Enrollment.objects.count(),
                "recent_enrollments": Enrollment.objects.select_related(
                    "student", "course"
                )[:8],
            }
        )
    else:
        student = Student.objects.filter(user=user).first()
        enrollments = (
            Enrollment.objects.select_related("student", "course").filter(
                student=student
            )
            if student
            else Enrollment.objects.none()
        )
        context.update(
            {
                "student_profile": student,
                "enrollment_count": enrollments.count(),
                "recent_enrollments": enrollments[:8],
            }
        )

    return render(request, "dashboard.html", context)


@login_required
def student_list_view(request):
    """List students (staff/admin see all; students see only themselves)."""
    user = request.user
    is_staff = _is_staff_or_admin(user)
    qs = Student.objects.select_related("user")

    if not is_staff:
        qs = qs.filter(user=user)

    status_filter = request.GET.get("status", "").strip()
    search_query = request.GET.get("search", "").strip()

    if status_filter in dict(Student.Status.choices):
        qs = qs.filter(status=status_filter)
    if search_query:
        qs = qs.filter(
            Q(student_id__icontains=search_query)
            | Q(name__icontains=search_query)
            | Q(email__icontains=search_query)
        )

    return render(
        request,
        "students/list.html",
        {
            "students": qs,
            "is_staff": is_staff,
            "status_filter": status_filter,
            "search_query": search_query,
            "statuses": Student.Status.choices,
        },
    )


@login_required
def student_detail_view(request, pk):
    """Show details and enrollments for a single student."""
    student = get_object_or_404(Student.objects.select_related("user"), pk=pk)
    if not _is_staff_or_admin(request.user) and student.user_id != request.user.id:
        raise PermissionDenied("You may only view your own student profile.")

    enrollments = student.enrollments.select_related("course")
    return render(
        request,
        "students/detail.html",
        {
            "student": student,
            "enrollments": enrollments,
            "is_staff": _is_staff_or_admin(request.user),
        },
    )


@login_required
def course_list_view(request):
    """List active courses with enrollment counts and search."""
    search_query = request.GET.get("search", "").strip()
    qs = Course.objects.select_related("instructor").annotate(
        num_enrolled=Count("enrollments")
    )
    if search_query:
        qs = qs.filter(
            Q(code__icontains=search_query)
            | Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    return render(
        request,
        "courses/list.html",
        {
            "courses": qs,
            "search_query": search_query,
            "is_staff": _is_staff_or_admin(request.user),
        },
    )


@login_required
def course_detail_view(request, pk):
    """Show course details and enrolled students (full roster for staff/admin)."""
    course = get_object_or_404(
        Course.objects.select_related("instructor"),
        pk=pk,
    )
    is_staff = _is_staff_or_admin(request.user)
    enrollments = course.enrollments.select_related("student")
    if not is_staff:
        enrollments = enrollments.filter(student__user=request.user)

    return render(
        request,
        "courses/detail.html",
        {
            "course": course,
            "enrollments": enrollments,
            "is_staff": is_staff,
        },
    )


@login_required
def enrollment_view(request):
    """View enrollments and allow staff/admin to enroll students or drop."""
    user = request.user
    is_staff = _is_staff_or_admin(user)

    if request.method == "POST":
        if not is_staff:
            messages.error(request, "Only staff or admins can manage enrollments.")
            return redirect("enrollment-list")

        action = request.POST.get("action", "enroll")
        if action == "drop":
            enrollment = get_object_or_404(
                Enrollment, pk=request.POST.get("enrollment_id")
            )
            drop_enrollment(enrollment=enrollment, actor=user)
            messages.success(request, "Enrollment removed.")
            return redirect("enrollment-list")

        student_id = request.POST.get("student")
        course_id = request.POST.get("course")
        student = get_object_or_404(Student, pk=student_id)
        course = get_object_or_404(Course, pk=course_id)
        try:
            enroll_student(student=student, course=course, actor=user)
            messages.success(
                request,
                f"Enrolled {student.name} in {course.code}.",
            )
        except BusinessRuleError as exc:
            messages.error(request, exc.message)
        return redirect("enrollment-list")

    enrollments = Enrollment.objects.select_related("student", "course")
    if not is_staff:
        enrollments = enrollments.filter(student__user=user)

    context = {
        "enrollments": enrollments,
        "is_staff": is_staff,
    }
    if is_staff:
        context["students"] = Student.objects.order_by("name")
        context["courses"] = Course.objects.order_by("code")

    return render(request, "enrollments/index.html", context)
