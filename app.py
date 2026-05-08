"""
Streamlit UI Layer for Student Enrollment Manager

Two-page application for college students to manage course enrollment.
- Dashboard: View enrolled classes, enroll in new courses, manage enrollments
- Class Details: View information about a specific course

Uses st.session_state to maintain state across navigation and page refreshes.
"""

import streamlit as st
import time
from typing import Optional, Dict, Any, List
import sys
from pathlib import Path

# Add parent directory to path to import backend modules
sys.path.insert(0, str(Path(__file__).parent))

import enrollment_service as service
import enrollment_db as db


# ============================================================================
# CONFIGURATION
# ============================================================================

CURRENT_STUDENT = {
    "user_id": "u100",
    "name": "Maya Patel",
    "email": "maya.patel@example.edu",
}

MESSAGE_DISPLAY_TIME = 4  # seconds
LOADING_DELAY = 1.5  # seconds


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================


def init_session_state() -> None:
    """Initialize session state with default values."""
    if "current_page" not in st.session_state:
        st.session_state.current_page = "dashboard"

    if "user_id" not in st.session_state:
        st.session_state.user_id = CURRENT_STUDENT["user_id"]
        st.session_state.user_email = CURRENT_STUDENT["email"]
        st.session_state.user_name = CURRENT_STUDENT["name"]
        st.session_state.user_role = "student"

    if "enrolled_classes" not in st.session_state:
        st.session_state.enrolled_classes = []

    if "available_courses" not in st.session_state:
        st.session_state.available_courses = []

    if "course_history" not in st.session_state:
        st.session_state.course_history = []

    if "selected_course_id" not in st.session_state:
        st.session_state.selected_course_id = None

    if "selected_class_for_action" not in st.session_state:
        st.session_state.selected_class_for_action = None

    if "enrollment_key_input" not in st.session_state:
        st.session_state.enrollment_key_input = ""

    if "last_message" not in st.session_state:
        st.session_state.last_message = None

    if "message_timestamp" not in st.session_state:
        st.session_state.message_timestamp = 0

    if "show_unenroll_confirmation" not in st.session_state:
        st.session_state.show_unenroll_confirmation = False

    if "unenroll_candidate" not in st.session_state:
        st.session_state.unenroll_candidate = None

    if "is_loading" not in st.session_state:
        st.session_state.is_loading = False


def load_user_data() -> None:
    """Load user enrollment data from backend."""
    try:
        dashboard = service.EnrollmentService.get_dashboard(st.session_state.user_id)
        st.session_state.enrolled_classes = dashboard["current_enrollments"]
        st.session_state.available_courses = dashboard["available_courses"]
        st.session_state.course_history = service.EnrollmentService.get_enrollment_history(
            st.session_state.user_id
        )
    except service.ValidationError as e:
        set_message("error", f"Failed to load data: {str(e)}")


# ============================================================================
# MESSAGE MANAGEMENT
# ============================================================================


def set_message(msg_type: str, text: str) -> None:
    """Set a message to display to the user.
    
    Args:
        msg_type: "success", "warning", or "error"
        text: Message text
    """
    st.session_state.last_message = {
        "type": msg_type,
        "text": text,
    }
    st.session_state.message_timestamp = time.time()


def display_message() -> None:
    """Display message if it exists and hasn't expired."""
    if not st.session_state.last_message:
        return

    elapsed = time.time() - st.session_state.message_timestamp
    if elapsed > MESSAGE_DISPLAY_TIME:
        st.session_state.last_message = None
        return

    msg = st.session_state.last_message
    msg_type = msg.get("type", "info")
    text = msg.get("text", "")

    if msg_type == "success":
        with st.container():
            col_msg, col_dismiss = st.columns([0.95, 0.05])
            with col_msg:
                st.success(text)
            with col_dismiss:
                if st.button("✕", key="dismiss_success"):
                    st.session_state.last_message = None
                    st.rerun()

    elif msg_type == "warning":
        with st.container():
            col_msg, col_dismiss = st.columns([0.95, 0.05])
            with col_msg:
                st.warning(text)
            with col_dismiss:
                if st.button("✕", key="dismiss_warning"):
                    st.session_state.last_message = None
                    st.rerun()

    elif msg_type == "error":
        with st.container():
            col_msg, col_dismiss = st.columns([0.95, 0.05])
            with col_msg:
                st.error(text)
            with col_dismiss:
                if st.button("✕", key="dismiss_error"):
                    st.session_state.last_message = None
                    st.rerun()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================


def simulate_loading(seconds: float = LOADING_DELAY) -> None:
    """Simulate loading with spinner and artificial delay."""
    with st.spinner("Loading..."):
        time.sleep(seconds)


def get_course_display_name(course: Dict[str, Any]) -> str:
    """Format course for display."""
    return f"{course['course_id']} - {course['course_name']}"


def find_course_in_list(course_id: str, courses: List[Dict]) -> Optional[Dict]:
    """Find a course by ID in a list."""
    for course in courses:
        if course["course_id"] == course_id:
            return course
    return None


# ============================================================================
# PAGE 1: DASHBOARD
# ============================================================================


def page_dashboard() -> None:
    """Render the main dashboard page."""
    st.title("Student Course Planner")

    display_message()

    # Create two-column layout
    left_col, divider_col, right_col = st.columns([1, 0.05, 1])

    # ========== LEFT SECTION: ENROLLED CLASSES ==========
    with left_col:
        st.subheader("📚 Enrolled Classes")

        if st.session_state.enrolled_classes:
            for course in st.session_state.enrolled_classes:
                with st.container(border=True):
                    col1, col2 = st.columns([0.85, 0.15])

                    with col1:
                        st.write(f"**{course['course_id']}**")
                        st.write(f"*{course['course_name']}*")
                        st.write(f"👨‍🏫 {course['instructor']}")
                        st.write(
                            f"Status: {'🟢 Enrolled' if course['status'] == 'enrolled' else '🔴 Unenrolled'}"
                        )

                    with col2:
                        if st.button(
                            "Select",
                            key=f"select_{course['course_id']}",
                            use_container_width=True,
                        ):
                            st.session_state.selected_class_for_action = course[
                                "course_id"
                            ]
                            st.rerun()

                    # Highlight selected class
                    if (
                        st.session_state.selected_class_for_action
                        == course["course_id"]
                    ):
                        st.info("✓ Selected")

        else:
            st.info("No enrolled classes yet. Start by entering an enrollment key!")

    # ========== DIVIDER ==========
    with divider_col:
        st.write("")

    # ========== RIGHT SECTION: THREE FUNCTIONAL AREAS ==========
    with right_col:
        # ===== PART 1: COURSE ENROLLMENT =====
        with st.container(border=True):
            st.subheader("🔑 Course Enrollment")

            enrollment_key = st.text_input(
                "Enter enrollment key",
                value=st.session_state.enrollment_key_input,
                key="enrollment_key",
                placeholder="e.g., MISY350-SPRING",
            )
            st.session_state.enrollment_key_input = enrollment_key

            if st.button("Enroll", use_container_width=True, type="primary"):
                if not enrollment_key.strip():
                    set_message("warning", "Please enter an enrollment key")
                    st.rerun()
                else:
                    try:
                        simulate_loading()
                        record = service.EnrollmentService.enroll_student(
                            st.session_state.user_id,
                            st.session_state.user_email,
                            enrollment_key,
                        )
                        # Reload data
                        load_user_data()
                        set_message(
                            "success",
                            f"Successfully enrolled in {record['course_id']}!",
                        )
                        st.session_state.enrollment_key_input = ""
                        st.rerun()
                    except service.ValidationError as e:
                        set_message("error", str(e))
                        st.rerun()

        st.divider()

        # ===== PART 2: GO TO CLASS =====
        with st.container(border=True):
            st.subheader("📖 Go to Class")

            if st.session_state.enrolled_classes:
                course_options = {
                    get_course_display_name(c): c["course_id"]
                    for c in st.session_state.enrolled_classes
                }

                selected_display = st.selectbox(
                    "Select a class",
                    options=list(course_options.keys()),
                    key="go_to_class_select",
                    label_visibility="collapsed",
                )

                if st.button(
                    "Go to Class", use_container_width=True, type="primary"
                ):
                    if not selected_display:
                        set_message("warning", "Please select a class first")
                        st.rerun()
                    else:
                        selected_course_id = course_options[selected_display]
                        st.session_state.selected_course_id = selected_course_id
                        st.session_state.current_page = "class_details"
                        simulate_loading()
                        st.rerun()
            else:
                st.info("Enroll in a class first to view details")

        st.divider()

        # ===== PART 3: UNENROLL =====
        with st.container(border=True):
            st.subheader("❌ Unenroll")

            if st.session_state.enrolled_classes:
                course_options = {
                    get_course_display_name(c): c["course_id"]
                    for c in st.session_state.enrolled_classes
                }

                selected_display = st.selectbox(
                    "Select a class to unenroll",
                    options=list(course_options.keys()),
                    key="unenroll_select",
                    label_visibility="collapsed",
                )

                if st.button(
                    "Unenroll",
                    use_container_width=True,
                    type="secondary",
                ):
                    if not selected_display:
                        set_message("warning", "Please select a class first")
                        st.rerun()
                    else:
                        selected_course_id = course_options[selected_display]
                        course = find_course_in_list(
                            selected_course_id, st.session_state.enrolled_classes
                        )
                        st.session_state.unenroll_candidate = course
                        st.session_state.show_unenroll_confirmation = True
                        st.rerun()
            else:
                st.info("No classes to unenroll from")

    # ===== UNENROLL CONFIRMATION MODAL =====
    if st.session_state.show_unenroll_confirmation:
        st.divider()
        with st.container(border=True):
            course = st.session_state.unenroll_candidate

            st.warning(
                f"⚠️ Are you sure you want to unenroll from **{course['course_id']} - {course['course_name']}**?\n\n"
                f"This action will soft-unenroll you from the course."
            )

            col1, col2, col3 = st.columns([1, 1, 2])

            with col1:
                if st.button(
                    "Confirm Unenroll",
                    use_container_width=True,
                    type="secondary",
                ):
                    try:
                        simulate_loading()
                        service.EnrollmentService.unenroll_student(
                            st.session_state.user_id,
                            course["course_id"],
                        )
                        # Reload data
                        load_user_data()
                        set_message(
                            "success",
                            f"Successfully unenrolled from {course['course_id']}",
                        )
                        st.session_state.show_unenroll_confirmation = False
                        st.session_state.unenroll_candidate = None
                        st.session_state.selected_class_for_action = None
                        st.session_state.enrollment_key_input = ""
                        st.rerun()
                    except service.ValidationError as e:
                        set_message("error", str(e))
                        st.rerun()

            with col2:
                if st.button(
                    "Cancel", use_container_width=True
                ):
                    st.session_state.show_unenroll_confirmation = False
                    st.session_state.unenroll_candidate = None
                    st.rerun()


# ============================================================================
# PAGE 2: CLASS DETAILS
# ============================================================================


def page_class_details() -> None:
    """Render the class details page."""
    if not st.session_state.selected_course_id:
        st.error("No class selected")
        if st.button("Back to Dashboard"):
            st.session_state.current_page = "dashboard"
            st.rerun()
        return

    # Find the selected course
    course = find_course_in_list(
        st.session_state.selected_course_id, st.session_state.enrolled_classes
    )

    if not course:
        st.error(f"Course not found: {st.session_state.selected_course_id}")
        if st.button("Back to Dashboard"):
            st.session_state.current_page = "dashboard"
            st.rerun()
        return

    # Header with back button
    col1, col2 = st.columns([0.1, 0.9])
    with col1:
        if st.button("◄ Back"):
            st.session_state.current_page = "dashboard"
            st.rerun()
    with col2:
        st.title(f"{course['course_id']} - {course['course_name']}")

    display_message()

    # Course information
    with st.container(border=True):
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Course ID**")
            st.write(course["course_id"])

            st.write("**Course Name**")
            st.write(course["course_name"])

        with col2:
            st.write("**Instructor**")
            st.write(course["instructor"])

            st.write("**Enrollment Status**")
            status_text = "✓ Enrolled" if course["status"] == "enrolled" else "✗ Unenrolled"
            st.write(status_text)

        st.write("**Enrollment Date**")
        st.write(course.get("enrolled_at", "N/A"))

    # Action buttons
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        if st.button("Back to Dashboard", use_container_width=True, type="primary"):
            st.session_state.current_page = "dashboard"
            st.rerun()

    with col2:
        if st.button("Refresh", use_container_width=True):
            load_user_data()
            st.rerun()


# ============================================================================
# MAIN APP ENTRY POINT
# ============================================================================


def main() -> None:
    """Main application entry point."""
    st.set_page_config(
        page_title="Student Course Planner",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    # Initialize session state
    init_session_state()

    # Load user data on first visit
    if not st.session_state.enrolled_classes:
        load_user_data()

    # Route to appropriate page
    if st.session_state.current_page == "dashboard":
        page_dashboard()
    elif st.session_state.current_page == "class_details":
        page_class_details()
    else:
        st.error(f"Unknown page: {st.session_state.current_page}")


if __name__ == "__main__":
    main()
