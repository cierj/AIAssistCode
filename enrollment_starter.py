"""
Module 8 Student Enrollment backend.

This module demonstrates clean separation of concerns:
- enrollment_db: Pure database operations (SQLite queries only)
- enrollment_service: Business logic, validation, and dashboard calculations
- enrollment_starter: Orchestration and CLI entry point

App idea:
    - a student opens a dashboard
    - the dashboard shows enrolled classes
    - the student enters an enrollment key to join another class
    - the database stores courses and enrollment records
    - a JSON snapshot is exported so students can inspect the seeded data

Focus:
    - student enrollment behavior
    - local SQLite database
    - enrollment keys
    - soft unenroll using status = "unenrolled"
    - clean layered architecture

Run with:
    enrollment_starter.py
"""

import json
from pathlib import Path

import enrollment_db as db
import enrollment_service as service


SNAPSHOT_PATH = Path(__file__).with_name("student_enrollment_snapshot.json")

CURRENT_STUDENT = {
    "user_id": "u100",
    "name": "Maya Patel",
    "email": "maya.patel@example.edu",
}

AVAILABLE_COURSE_KEYS = [
    {
        "course_id": "MISY350",
        "course_name": "Python for Business Analytics",
        "instructor": "Dr. Rivera",
        "enrollment_key": "MISY350-SPRING",
    },
    {
        "course_id": "DATA210",
        "course_name": "Data Storytelling",
        "instructor": "Prof. Morgan",
        "enrollment_key": "DATA210-SPRING",
    },
    {
        "course_id": "WEB220",
        "course_name": "Web Apps With Streamlit",
        "instructor": "Dr. Chen",
        "enrollment_key": "WEB220-SPRING",
    },
]

SAMPLE_ENROLLMENTS = [
    ("u100", "maya.patel@example.edu", "MISY350", "enrolled"),
    ("u100", "maya.patel@example.edu", "DATA210", "unenrolled"),
    ("u101", "alex@example.edu", "MISY350", "enrolled"),
    ("u102", "blair@example.edu", "WEB220", "enrolled"),
]


def seed_sample_data() -> None:
    """Seed courses, enrollment keys, and a few practice enrollment records."""
    courses_data = [
        (
            course["course_id"],
            course["course_name"],
            course["instructor"],
            course["enrollment_key"],
        )
        for course in AVAILABLE_COURSE_KEYS
    ]
    db.insert_courses(courses_data)
    db.bulk_insert_enrollments(SAMPLE_ENROLLMENTS)


def export_database_snapshot(path: Path = SNAPSHOT_PATH) -> None:
    """Write seeded database content to JSON so students can inspect it."""
    snapshot = {
        "current_student": CURRENT_STUDENT,
        "available_courses": service.EnrollmentService.get_available_courses(),
        "enrollment_table": db.get_all_enrollments_joined(),
    }
    path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")


def main() -> None:
    """Terminal runner for checking behavior before the UI exists."""
    db.create_tables()
    seed_sample_data()

    user_id = CURRENT_STUDENT["user_id"]
    email = CURRENT_STUDENT["email"]

    print("Current student:")
    print(CURRENT_STUDENT)

    print("\nAvailable enrollment keys:")
    print(service.EnrollmentService.get_available_courses())

    print("\nInitial enrolled classes:")
    dashboard = service.EnrollmentService.get_dashboard(user_id)
    print(dashboard["current_enrollments"])

    print("\nStudent enters key DATA210-SPRING:")
    try:
        record = service.EnrollmentService.enroll_student(user_id, email, "DATA210-SPRING")
        print(record)
    except service.ValidationError as e:
        print(f"Error: {e}")

    print("\nUpdated enrolled classes:")
    dashboard = service.EnrollmentService.get_dashboard(user_id)
    print(dashboard["current_enrollments"])

    print("\nStudent summary:")
    print(service.EnrollmentService.get_enrollment_summary(user_id))

    export_database_snapshot()
    print(f"\nDatabase snapshot written to: {SNAPSHOT_PATH}")


if __name__ == "__main__":
    main()
