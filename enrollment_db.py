"""
Database layer for enrollment manager.

Handles all SQLite operations. Contains no business logic.
All queries are parameterized to prevent SQL injection.
"""

import sqlite3
from pathlib import Path
from typing import Any, Optional


DB_PATH = Path(__file__).with_name("student_enrollment_practice.db")

STATUS_ENROLLED = "enrolled"
STATUS_UNENROLLED = "unenrolled"


def connect() -> sqlite3.Connection:
    """Open a database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables() -> None:
    """Create the courses and enrollments tables."""
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
                course_id TEXT PRIMARY KEY,
                course_name TEXT NOT NULL,
                instructor TEXT NOT NULL,
                enrollment_key TEXT NOT NULL UNIQUE
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS enrollments (
                enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                email TEXT NOT NULL,
                course_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'enrolled',
                enrolled_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, course_id),
                FOREIGN KEY(course_id) REFERENCES courses(course_id)
            )
            """
        )


def rows_to_dicts(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Convert SQLite rows into dictionaries."""
    return [dict(row) for row in rows]


# ============================================================================
# COURSE QUERIES
# ============================================================================


def insert_courses(courses: list[tuple[str, str, str, str]]) -> None:
    """Insert courses into the database (course_id, course_name, instructor, enrollment_key)."""
    with connect() as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO courses (
                course_id, course_name, instructor, enrollment_key
            )
            VALUES (?, ?, ?, ?)
            """,
            courses,
        )


def get_all_courses() -> list[dict[str, Any]]:
    """Retrieve all courses ordered by course_id."""
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT course_id, course_name, instructor, enrollment_key
            FROM courses
            ORDER BY course_id
            """
        ).fetchall()
    return rows_to_dicts(rows)


def get_course_by_enrollment_key(enrollment_key: str) -> Optional[dict[str, Any]]:
    """Find a course by exact enrollment key match."""
    with connect() as connection:
        row = connection.execute(
            """
            SELECT course_id, course_name, instructor, enrollment_key
            FROM courses
            WHERE enrollment_key = ?
            """,
            (enrollment_key,),
        ).fetchone()
    return dict(row) if row else None


# ============================================================================
# ENROLLMENT QUERIES
# ============================================================================


def insert_or_reactivate_enrollment(
    user_id: str,
    email: str,
    course_id: str,
    status: str,
) -> None:
    """Insert new enrollment or update existing one (upsert)."""
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO enrollments (user_id, email, course_id, status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, course_id)
            DO UPDATE SET
                email = excluded.email,
                status = excluded.status,
                enrolled_at = CURRENT_TIMESTAMP
            """,
            (user_id, email, course_id, status),
        )


def get_enrollments_by_status(
    user_id: str,
    status: str,
) -> list[dict[str, Any]]:
    """Get enrollments for a user with a specific status."""
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT
                e.enrollment_id,
                e.user_id,
                e.email,
                e.course_id,
                c.course_name,
                c.instructor,
                e.status,
                e.enrolled_at
            FROM enrollments e
            JOIN courses c ON c.course_id = e.course_id
            WHERE e.user_id = ? AND e.status = ?
            ORDER BY c.course_id
            """,
            (user_id, status),
        ).fetchall()
    return rows_to_dicts(rows)


def get_all_enrollments_for_user(user_id: str) -> list[dict[str, Any]]:
    """Get all enrollments for a user (including unenrolled)."""
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT
                e.enrollment_id,
                e.user_id,
                e.email,
                e.course_id,
                c.course_name,
                c.instructor,
                e.status,
                e.enrolled_at
            FROM enrollments e
            JOIN courses c ON c.course_id = e.course_id
            WHERE e.user_id = ?
            ORDER BY c.course_id
            """,
            (user_id,),
        ).fetchall()
    return rows_to_dicts(rows)


def get_enrollment_record(
    user_id: str,
    course_id: str,
) -> Optional[dict[str, Any]]:
    """Get a specific enrollment record for a user and course."""
    with connect() as connection:
        row = connection.execute(
            """
            SELECT enrollment_id, user_id, email, course_id, status, enrolled_at
            FROM enrollments
            WHERE user_id = ? AND course_id = ?
            """,
            (user_id, course_id),
        ).fetchone()
    return dict(row) if row else None


def update_enrollment_status(
    user_id: str,
    course_id: str,
    status: str,
) -> bool:
    """Update enrollment status for a user and course. Returns True if updated."""
    with connect() as connection:
        cursor = connection.execute(
            """
            UPDATE enrollments
            SET status = ?
            WHERE user_id = ? AND course_id = ?
            """,
            (status, user_id, course_id),
        )
    return cursor.rowcount > 0


def get_all_enrollments_joined() -> list[dict[str, Any]]:
    """Get all enrollment records with course details (for exports/snapshots)."""
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT
                e.enrollment_id,
                e.user_id,
                e.email,
                e.course_id,
                c.course_name,
                c.instructor,
                e.status,
                e.enrolled_at
            FROM enrollments e
            JOIN courses c ON c.course_id = e.course_id
            ORDER BY e.user_id, e.course_id
            """
        ).fetchall()
    return rows_to_dicts(rows)


def bulk_insert_enrollments(
    enrollments: list[tuple[str, str, str, str]]
) -> None:
    """Bulk insert enrollments (user_id, email, course_id, status)."""
    with connect() as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO enrollments (user_id, email, course_id, status)
            VALUES (?, ?, ?, ?)
            """,
            enrollments,
        )
