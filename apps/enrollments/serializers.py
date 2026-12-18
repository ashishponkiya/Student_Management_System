"""API serializers for enrollments."""

from rest_framework import serializers

from apps.enrollments.models import Enrollment
from apps.enrollments.services import assign_grade, enroll_student


class EnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for reading and creating/updating enrollments."""

    student_name = serializers.CharField(source="student.name", read_only=True)
    student_code = serializers.CharField(source="student.student_id", read_only=True)
    course_code = serializers.CharField(source="course.code", read_only=True)
    course_title = serializers.CharField(source="course.title", read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "student_code",
            "student_name",
            "course",
            "course_code",
            "course_title",
            "enrolled_on",
            "grade",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "student_code",
            "student_name",
            "course_code",
            "course_title",
            "created_at",
            "updated_at",
        ]
        validators = []

    def create(self, validated_data):
        request = self.context.get("request")
        actor = request.user if request else None
        grade = validated_data.pop("grade", "")
        enrollment = enroll_student(
            student=validated_data["student"],
            course=validated_data["course"],
            enrolled_on=validated_data.get("enrolled_on"),
            actor=actor,
        )
        if grade:
            enrollment = assign_grade(enrollment=enrollment, grade=grade, actor=actor)
        return enrollment

    def update(self, instance, validated_data):
        request = self.context.get("request")
        actor = request.user if request else None
        if "grade" in validated_data:
            instance = assign_grade(
                enrollment=instance,
                grade=validated_data["grade"],
                actor=actor,
            )
        return instance
