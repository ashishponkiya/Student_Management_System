"""Management command to seed realistic demo data idempotently."""

import os
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.services import create_user
from apps.core.exceptions import BusinessRuleError
from apps.courses.models import Course
from apps.enrollments.models import Enrollment
from apps.enrollments.services import enroll_student
from apps.students.models import Student

User = get_user_model()

COURSE_DATA = [
    ("CS101", "Introduction to Computer Science", 4, 25),
    ("CS201", "Data Structures and Algorithms", 4, 20),
    ("CS301", "Database Management Systems", 3, 18),
    ("CS305", "Web Engineering with Django", 3, 15),
    ("CS401", "Distributed Systems", 4, 12),
    ("MATH101", "Calculus I", 4, 25),
    ("MATH202", "Linear Algebra", 3, 20),
    ("STAT201", "Probability and Statistics", 3, 18),
    ("SE301", "Software Engineering Practices", 3, 20),
    ("AI401", "Introduction to Machine Learning", 4, 10),
]

STUDENT_NAMES = [
    ("Aarav", "Sharma"),
    ("Maya", "Patel"),
    ("Liam", "Johnson"),
    ("Sophia", "Williams"),
    ("Noah", "Brown"),
    ("Priya", "Nair"),
    ("Ethan", "Davis"),
    ("Zara", "Khan"),
    ("Lucas", "Miller"),
    ("Ananya", "Iyer"),
    ("Oliver", "Wilson"),
    ("Chloe", "Moore"),
    ("Rohan", "Mehta"),
    ("Emma", "Taylor"),
    ("Elijah", "Anderson"),
    ("Diya", "Verma"),
    ("James", "Thomas"),
    ("Isabella", "Jackson"),
    ("Kabir", "Joshi"),
    ("Mia", "White"),
]

GRADES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", ""]


class Command(BaseCommand):
    help = "Seed demo data: 1 admin, 2 staff, 20 students, 10 courses, enrollments."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            type=str,
            default=os.environ.get("SEED_DEFAULT_PASSWORD", "DemoPass123!"),
            help="Password assigned to newly created demo users.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]

        admin_user = self._get_or_create_user(
            username="admin",
            email="admin@sms.example.com",
            first_name="System",
            last_name="Admin",
            role=User.Role.ADMIN,
            password=password,
            is_superuser=True,
        )

        staff_users = [
            self._get_or_create_user(
                username="prof_smith",
                email="smith@sms.example.com",
                first_name="Elena",
                last_name="Smith",
                role=User.Role.STAFF,
                password=password,
            ),
            self._get_or_create_user(
                username="prof_patel",
                email="patel@sms.example.com",
                first_name="Rajesh",
                last_name="Patel",
                role=User.Role.STAFF,
                password=password,
            ),
        ]

        courses = []
        for idx, (code, title, credits, capacity) in enumerate(COURSE_DATA):
            instructor = staff_users[idx % len(staff_users)]
            course, _ = Course.all_objects.get_or_create(
                code=code,
                defaults={
                    "title": title,
                    "description": f"Comprehensive course covering {title.lower()}.",
                    "credits": credits,
                    "capacity": capacity,
                    "instructor": instructor,
                },
            )
            courses.append(course)

        students = []
        base_enrollment_date = date(2025, 1, 15)
        for idx, (first, last) in enumerate(STUDENT_NAMES, start=1):
            username = f"student{idx:02d}"
            email = f"{username}@sms.example.com"
            user = self._get_or_create_user(
                username=username,
                email=email,
                first_name=first,
                last_name=last,
                role=User.Role.STUDENT,
                password=password,
            )
            status = (
                Student.Status.GRADUATED
                if idx in (19, 20)
                else (Student.Status.INACTIVE if idx == 18 else Student.Status.ACTIVE)
            )
            student, _ = Student.all_objects.get_or_create(
                student_id=f"STU{idx:04d}",
                defaults={
                    "user": user,
                    "name": f"{first} {last}",
                    "email": email,
                    "date_of_birth": date(2002 + (idx % 4), (idx % 12) + 1, 10),
                    "phone": f"+1-555-01{idx:02d}",
                    "enrollment_date": base_enrollment_date + timedelta(days=idx * 3),
                    "status": status,
                },
            )
            students.append(student)

        enrollments_created = 0
        for s_idx, student in enumerate(students):
            for offset in range(3):
                course = courses[(s_idx + offset) % len(courses)]
                if Enrollment.objects.filter(student=student, course=course).exists():
                    continue
                try:
                    enrollment = enroll_student(
                        student=student,
                        course=course,
                        enrolled_on=base_enrollment_date
                        + timedelta(days=s_idx + offset),
                        actor=admin_user,
                    )
                    grade = GRADES[(s_idx + offset) % len(GRADES)]
                    if grade:
                        enrollment.grade = grade
                        enrollment.save(update_fields=["grade", "updated_at"])
                    enrollments_created += 1
                except BusinessRuleError:
                    continue

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: 1 admin, {len(staff_users)} staff, "
                f"{len(students)} students, {len(courses)} courses, "
                f"{enrollments_created} new enrollments."
            )
        )

    def _get_or_create_user(
        self,
        *,
        username,
        email,
        first_name,
        last_name,
        role,
        password,
        is_superuser=False,
    ):
        user = User.objects.filter(username=username).first()
        if user:
            return user
        user = create_user(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role,
            password=password,
        )
        if is_superuser:
            user.is_superuser = True
            user.is_staff = True
            user.save(update_fields=["is_superuser", "is_staff"])
        return user
