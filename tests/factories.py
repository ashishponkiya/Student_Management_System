"""factory_boy factories for test data."""

from datetime import date

from django.contrib.auth import get_user_model

import factory

from apps.courses.models import Course
from apps.enrollments.models import Enrollment
from apps.students.models import Student

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    role = User.Role.STUDENT
    is_active = True

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        raw = extracted or "TestPass123!"
        self.set_password(raw)
        if create:
            self.save(update_fields=["password"])


class AdminFactory(UserFactory):
    role = User.Role.ADMIN
    is_staff = True
    is_superuser = True


class StaffFactory(UserFactory):
    role = User.Role.STAFF
    is_staff = True


class StudentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Student

    user = factory.SubFactory(UserFactory, role=User.Role.STUDENT)
    student_id = factory.Sequence(lambda n: f"STU{n:04d}")
    name = factory.Faker("name")
    email = factory.Sequence(lambda n: f"student{n}@example.com")
    date_of_birth = date(2003, 5, 15)
    phone = "+1-555-0100"
    enrollment_date = date(2025, 1, 15)
    status = Student.Status.ACTIVE


class CourseFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Course

    code = factory.Sequence(lambda n: f"CS{100 + n}")
    title = factory.Sequence(lambda n: f"Course Title {n}")
    description = "Sample course description."
    credits = 3
    capacity = 30
    instructor = factory.SubFactory(StaffFactory)


class EnrollmentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Enrollment

    student = factory.SubFactory(StudentFactory)
    course = factory.SubFactory(CourseFactory)
    enrolled_on = date(2025, 2, 1)
    grade = ""
