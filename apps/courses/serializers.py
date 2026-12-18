"""API serializers for courses."""

from django.contrib.auth import get_user_model

from rest_framework import serializers

from apps.courses.models import Course
from apps.courses.services import create_course, update_course

User = get_user_model()


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for Course objects including computed capacity metrics."""

    instructor_name = serializers.SerializerMethodField()
    enrolled_count = serializers.IntegerField(read_only=True)
    available_seats = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "code",
            "title",
            "description",
            "credits",
            "capacity",
            "instructor",
            "instructor_name",
            "enrolled_count",
            "available_seats",
            "is_full",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "instructor_name",
            "enrolled_count",
            "available_seats",
            "is_full",
            "created_at",
            "updated_at",
        ]

    def get_instructor_name(self, obj) -> str:
        if not obj.instructor:
            return ""
        return obj.instructor.get_full_name() or obj.instructor.username

    def validate_credits(self, value):
        if not (1 <= value <= 10):
            raise serializers.ValidationError("Credits must be between 1 and 10.")
        return value

    def validate_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("Capacity must be at least 1.")
        return value

    def validate_instructor(self, value):
        if value and value.role not in (User.Role.STAFF, User.Role.ADMIN):
            raise serializers.ValidationError(
                "Course instructor must have STAFF or ADMIN role."
            )
        return value

    def create(self, validated_data):
        return create_course(**validated_data)

    def update(self, instance, validated_data):
        validated_data.pop("code", None)
        return update_course(course=instance, **validated_data)
