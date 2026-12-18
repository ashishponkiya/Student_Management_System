"""Domain exceptions and consistent DRF exception handler."""

import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("apps.api.errors")


class BusinessRuleError(Exception):
    """Base exception for domain/business-rule violations."""

    code = "BUSINESS_RULE_VIOLATION"
    default_message = "A business rule violation occurred."
    http_status = status.HTTP_400_BAD_REQUEST

    def __init__(self, message=None, code=None, details=None, http_status=None):
        self.message = message or self.default_message
        if code is not None:
            self.code = code
        self.details = details or {}
        if http_status is not None:
            self.http_status = http_status
        super().__init__(self.message)


class DuplicateEnrollmentError(BusinessRuleError):
    code = "DUPLICATE_ENROLLMENT"
    default_message = "Student is already enrolled in this course."
    http_status = status.HTTP_409_CONFLICT


class CourseFullError(BusinessRuleError):
    code = "COURSE_FULL"
    default_message = "Course has reached its maximum enrollment capacity."
    http_status = status.HTTP_400_BAD_REQUEST


class CourseDeletedError(BusinessRuleError):
    code = "COURSE_DELETED"
    default_message = "Cannot enroll in a deleted course."
    http_status = status.HTTP_400_BAD_REQUEST


class StudentDeletedError(BusinessRuleError):
    code = "STUDENT_DELETED"
    default_message = "Cannot enroll a deleted student."
    http_status = status.HTTP_400_BAD_REQUEST


STATUS_CODE_MAP = {
    status.HTTP_400_BAD_REQUEST: "VALIDATION_ERROR",
    status.HTTP_401_UNAUTHORIZED: "AUTHENTICATION_FAILED",
    status.HTTP_403_FORBIDDEN: "PERMISSION_DENIED",
    status.HTTP_404_NOT_FOUND: "NOT_FOUND",
    status.HTTP_405_METHOD_NOT_ALLOWED: "METHOD_NOT_ALLOWED",
    status.HTTP_409_CONFLICT: "CONFLICT",
    status.HTTP_429_TOO_MANY_REQUESTS: "RATE_LIMITED",
}


def custom_exception_handler(exc, context):
    """Normalize DRF and domain exceptions to {code, message, details}."""
    view = context.get("view")
    request = context.get("request")
    path = getattr(request, "path", "")
    method = getattr(request, "method", "")

    if isinstance(exc, BusinessRuleError):
        logger.warning(
            "business_rule_error",
            extra={
                "event": "business_rule_error",
                "code": exc.code,
                "error_message": exc.message,
                "path": path,
                "method": method,
                "view": view.__class__.__name__ if view else "",
            },
        )
        return Response(
            {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
            status=exc.http_status,
        )

    response = exception_handler(exc, context)
    if response is None:
        return None

    error_code = STATUS_CODE_MAP.get(response.status_code, "API_ERROR")
    data = response.data

    if isinstance(data, dict):
        if "detail" in data:
            message = str(data["detail"])
            details = {k: v for k, v in data.items() if k != "detail"}
        else:
            message = "Request validation failed."
            details = data
    elif isinstance(data, list):
        message = str(data[0]) if data else "Request failed."
        details = {"errors": data}
    else:
        message = str(data)
        details = {}

    if response.status_code >= 400:
        logger.warning(
            "api_error",
            extra={
                "event": "api_error",
                "status_code": response.status_code,
                "code": error_code,
                "path": path,
                "method": method,
                "view": view.__class__.__name__ if view else "",
            },
        )

    response.data = {
        "code": error_code,
        "message": message,
        "details": details,
    }
    return response
