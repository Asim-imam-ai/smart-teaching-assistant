"""Shared domain constants. Role assignments are never accepted from public signup."""
from enum import StrEnum


class PlatformRole(StrEnum):
    USER = "user"
    ADMIN = "admin"


class OrganizationRole(StrEnum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class RecordStatus(StrEnum):
    ACTIVE = "active"
    DISABLED = "disabled"


class EnrollmentStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class Difficulty(StrEnum):
    EASY = "easy"
    MIXED = "mixed"
    HARD = "hard"


TOPIC_STATUS_SUBMITTED = "submitted"
REFRESH_COOKIE_NAME = "sta_refresh"
CSRF_HEADER_NAME = "X-CSRF-Token"
