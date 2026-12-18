"""API serializers for students."""

from rest_framework import serializers

from apps.students.models import Student
from apps.students.services import create_student, update_student


class StudentSerializer(serializers.ModelSerializer):
    """Serializer for reading and managing Student profiles."""

    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Student
        fields = [
            "id",
            "user",
            "username",
            "student_id",
            "name",
            "email",
            "date_of_birth",
            "phone",
            "enrollment_date",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "username", "created_at", "updated_at"]

    def validate_student_id(self, value):
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Student ID cannot be blank.")
        return value

    def create(self, validated_data):
        return create_student(**validated_data)

    def update(self, instance, validated_data):
        # Students cannot change their own user link or student_id
        request = self.context.get("request")
        if request and request.user.is_student:
            validated_data.pop("status", None)
            validated_data.pop("enrollment_date", None)
        validated_data.pop("user", None)
        validated_data.pop("student_id", None)
        return update_student(student=instance, **validated_data)
