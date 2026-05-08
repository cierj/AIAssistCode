"""
Service layer for enrollment manager.

Contains all business logic, validation, and dashboard calculations.
Delegates database operations to enrollment_db module.
"""

from typing import Any, Optional

import enrollment_db as db


STATUS_ENROLLED = "enrolled"
STATUS_UNENROLLED = "unenrolled"


class ValidationError(Exception):
    """Raised when validation fails."""

    pass


class EnrollmentService:
    """Manages student enrollments with business logic and validation."""

    @staticmethod
    def validate_user_id(user_id: str) -> bool:
        """Validate that user_id is provided and non-empty."""
        return bool(user_id and user_id.strip())

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate that email is provided and contains @."""
        return bool(email and "@" in email and email.strip())

    @staticmethod
    def validate_enrollment_key(enrollment_key: str) -> bool:
        """Validate that enrollment_key is provided and non-empty."""
        return bool(enrollment_key and enrollment_key.strip())

    @staticmethod
    def normalize_enrollment_key(enrollment_key: str) -> str:
        """Normalize enrollment key to uppercase and stripped."""
        return enrollment_key.strip().upper()

    @staticmethod
    def get_available_courses() -> list[dict[str, Any]]:
        """Get all available courses for enrollment."""
        return db.get_all_courses()

    @staticmethod
    def get_course_by_key(enrollment_key: str) -> Optional[dict[str, Any]]:
        """
        Find a course by enrollment key.

        Business logic:
        - Validates enrollment key format
        - Normalizes key to uppercase
        """
        if not EnrollmentService.validate_enrollment_key(enrollment_key):
            raise ValidationError("Enrollment key is required")

        normalized_key = EnrollmentService.normalize_enrollment_key(enrollment_key)
        course = db.get_course_by_enrollment_key(normalized_key)

        if not course:
            raise ValidationError(f"No course found with key: {enrollment_key}")

        return course

    @staticmethod
    def get_dashboard(user_id: str) -> dict[str, Any]:
        """
        Get dashboard state for a student.

        Dashboard meaning includes:
        - Currently enrolled classes
        - Summary counts
        - Available enrollment keys for reference
        """
        if not EnrollmentService.validate_user_id(user_id):
            raise ValidationError("User ID is required")

        current_enrollments = db.get_enrollments_by_status(user_id, STATUS_ENROLLED)
        history = db.get_all_enrollments_for_user(user_id)

        summary = {
            "total_records": len(history),
            STATUS_ENROLLED: sum(1 for r in history if r["status"] == STATUS_ENROLLED),
            STATUS_UNENROLLED: sum(
                1 for r in history if r["status"] == STATUS_UNENROLLED
            ),
        }

        return {
            "user_id": user_id,
            "current_enrollments": current_enrollments,
            "summary": summary,
            "available_courses": db.get_all_courses(),
        }

    @staticmethod
    def get_enrollment_history(user_id: str) -> list[dict[str, Any]]:
        """Get all enrollment records for a student (including unenrolled)."""
        if not EnrollmentService.validate_user_id(user_id):
            raise ValidationError("User ID is required")

        return db.get_all_enrollments_for_user(user_id)

    @staticmethod
    def get_enrollment_record(
        user_id: str,
        course_id: str,
    ) -> Optional[dict[str, Any]]:
        """Get a specific enrollment record."""
        if not EnrollmentService.validate_user_id(user_id):
            raise ValidationError("User ID is required")

        if not course_id or not course_id.strip():
            raise ValidationError("Course ID is required")

        return db.get_enrollment_record(user_id, course_id)

    @staticmethod
    def enroll_student(
        user_id: str,
        email: str,
        enrollment_key: str,
    ) -> dict[str, Any]:
        """
        Enroll or reactivate a student using an enrollment key.

        Business validation includes:
        - User ID is provided
        - Email is valid format
        - Enrollment key is provided and exists
        """
        if not EnrollmentService.validate_user_id(user_id):
            raise ValidationError("User ID is required")

        if not EnrollmentService.validate_email(email):
            raise ValidationError("Valid email address is required")

        try:
            course = EnrollmentService.get_course_by_key(enrollment_key)
        except ValidationError as e:
            raise ValidationError(f"Cannot enroll: {str(e)}")

        # Insert or reactivate the enrollment
        db.insert_or_reactivate_enrollment(
            user_id,
            email,
            course["course_id"],
            STATUS_ENROLLED,
        )

        # Return the updated enrollment record
        record = db.get_enrollment_record(user_id, course["course_id"])
        if not record:
            raise ValidationError("Failed to create enrollment record")

        return record

    @staticmethod
    def unenroll_student(user_id: str, course_id: str) -> bool:
        """
        Soft-unenroll a student by changing status.

        Business validation includes:
        - User ID is provided
        - Course ID is provided
        - Enrollment exists
        """
        if not EnrollmentService.validate_user_id(user_id):
            raise ValidationError("User ID is required")

        if not course_id or not course_id.strip():
            raise ValidationError("Course ID is required")

        # Check enrollment exists before updating
        record = db.get_enrollment_record(user_id, course_id)
        if not record:
            raise ValidationError(
                f"No enrollment found for user {user_id} in course {course_id}"
            )

        # Soft unenroll (change status, don't delete)
        success = db.update_enrollment_status(user_id, course_id, STATUS_UNENROLLED)

        if not success:
            raise ValidationError("Failed to unenroll student")

        return success

    @staticmethod
    def get_enrollment_summary(user_id: str) -> dict[str, int]:
        """
        Get enrollment summary counts for a student.

        Dashboard meaning: Used to show student's enrollment status overview.
        """
        if not EnrollmentService.validate_user_id(user_id):
            raise ValidationError("User ID is required")

        history = db.get_all_enrollments_for_user(user_id)

        return {
            "total_records": len(history),
            STATUS_ENROLLED: sum(1 for r in history if r["status"] == STATUS_ENROLLED),
            STATUS_UNENROLLED: sum(
                1 for r in history if r["status"] == STATUS_UNENROLLED
            ),
        }
