# Student Course Enrollment App - Streamlit UI

## Overview

A two-page Streamlit web application for college students to manage course enrollment. This app provides a clean, intuitive interface for viewing enrolled courses, enrolling in new courses, and managing enrollment status.

## Architecture

The application follows a clean 3-layer architecture:

```
app.py (Streamlit UI Layer)
    ↓ imports
enrollment_service.py (Business Logic Layer)
    ↓ uses
enrollment_db.py (Database Layer)
    ↓ queries
SQLite Database
```

### Components

1. **Streamlit UI Layer** (`app.py`)
   - Two-page application (Dashboard & Class Details)
   - Session state management
   - Message system with auto-clear
   - Loading indicators and confirmations

2. **Service Layer** (`enrollment_service.py`)
   - Business logic and validation
   - Enrollment operations
   - Dashboard data aggregation

3. **Database Layer** (`enrollment_db.py`)
   - Pure SQLite operations
   - Query functions for courses and enrollments

## Features

### Dashboard Page (Main Interface)

**Layout**: Split view with two sections separated by divider

**Left Section - Enrolled Classes**
- List of currently enrolled courses
- Displays course ID, name, instructor
- Click "Select" button to choose a course
- Visual indicator for selected course

**Right Section - Three Functional Areas**

1. **Course Enrollment**
   - Text input for enrollment key
   - "Enroll" button to join a new course
   - Validation for empty input
   - Error handling for invalid keys

2. **Go to Class**
   - Dropdown to select from enrolled classes
   - "Go to Class" button to view course details
   - Navigates to Class Details page

3. **Unenroll**
   - Dropdown to select a course
   - "Unenroll" button (red/danger styling)
   - Confirmation modal before unenroll
   - Soft-unenroll (updates status, doesn't delete)

### Class Details Page

**Header**
- Back button for navigation
- Course title display

**Course Information**
- Course ID
- Course Name
- Instructor
- Enrollment Status
- Enrollment Date

**Actions**
- Back to Dashboard button
- Refresh button

## Session State Management

The app maintains complete state using `st.session_state`:

```python
st.session_state = {
    # Navigation
    'current_page': 'dashboard' or 'class_details',
    'selected_course_id': str,
    
    # User Data
    'user_id': str,
    'user_email': str,
    'user_name': str,
    'user_role': 'student',
    
    # Class Data
    'enrolled_classes': list,
    'available_courses': list,
    'course_history': list,
    
    # UI State
    'selected_class_for_action': str,
    'enrollment_key_input': str,
    
    # Messages
    'last_message': {'type': 'success|warning|error', 'text': str},
    'message_timestamp': float,
    
    # Modals
    'show_unenroll_confirmation': bool,
    'unenroll_candidate': dict,
    
    # Loading
    'is_loading': bool,
}
```

**Benefits**
- Data persists across page refreshes
- State maintained during navigation
- Clear separation of concerns
- Easy debugging and testing

## Message System

### Message Types

1. **Success** (Green)
   - "Successfully enrolled in [Course Name]!"
   - "Successfully unenrolled from [Course Name]"

2. **Warning** (Yellow)
   - "Please enter an enrollment key"
   - "Please select a class first"
   - "You are already enrolled in this course"

3. **Error** (Red)
   - "No course found with key: [KEY]"
   - "Invalid enrollment key or course not found"
   - "Failed to unenroll. Please try again."

### Auto-Clear Behavior
- Messages display for 4 seconds
- Manual dismiss button available
- Auto-clear on new action

## UX Features

### Loading Indicators
- Artificial 1.5 second delay for natural feel
- Spinner animation during operations
- Prevents double-clicks

### Confirmations
- Modal dialog for destructive actions (unenroll)
- Clear warning message
- Confirm/Cancel buttons

### Validation
- Input validation with helpful warnings
- Error handling with descriptive messages
- Prevents invalid states

### Responsive Design
- Works on desktop, tablet, and mobile
- Two-column layout with divider on dashboard
- Collapsible sidebar

## Installation & Setup

### Prerequisites
- Python 3.8+
- Streamlit 1.28+
- SQLite3 (included with Python)

### Install Dependencies

```bash
cd ai-assisted-coding-project-enrollment-manager
pip install streamlit
```

### Initialize Database

The database is automatically created on first run:

```bash
python enrollment_starter.py
```

This seeds the database with sample courses and enrollments.

## Running the App

### Start Streamlit Server

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### File Structure

```
ai-assisted-coding-project-enrollment-manager/
├── app.py                              # Main Streamlit UI (this file)
├── enrollment_service.py               # Business logic & validation
├── enrollment_db.py                    # Database operations
├── enrollment_starter.py               # Backend entry point
├── student_enrollment_practice.db      # SQLite database
├── student_enrollment_snapshot.json    # Data snapshot
├── streamlit_ui_plan.md                # UI design plan
├── APP_README.md                       # This file
└── requirements.txt                    # Python dependencies
```

## Workflow Examples

### Example 1: Enroll in a New Course

1. User opens app (Dashboard page)
2. Enters enrollment key in "Course Enrollment" section
3. Clicks "Enroll" button
4. Loading spinner appears (1.5 sec)
5. Success message displays
6. New course appears in "Enrolled Classes" list
7. Input clears automatically

### Example 2: View Course Details

1. User clicks "Select" next to an enrolled course
2. Course is highlighted in the list
3. Selects same course from "Go to Class" dropdown
4. Clicks "Go to Class" button
5. Loading spinner appears (1.5 sec)
6. Navigates to Class Details page
7. Displays course information
8. User can "Back to Dashboard" or "Refresh"

### Example 3: Unenroll from Course

1. User selects a course from "Unenroll" dropdown
2. Clicks "Unenroll" button (red)
3. Confirmation modal appears with warning
4. User clicks "Confirm Unenroll"
5. Loading spinner appears (1.5 sec)
6. Success message displays
7. Course removed from "Enrolled Classes" list
8. Database record updated (soft-unenroll)

## Data Persistence

### Session State Persistence
- Streamlit automatically persists session state
- Data survives browser refresh
- Data survives sidebar interactions
- Data lost only when browser session ends

### Database Persistence
- All enrollment changes saved to SQLite
- Soft unenroll updates status (doesn't delete)
- Historical enrollment records maintained
- Supports future audit trails

## Error Handling

### Input Validation
- Empty enrollment keys caught and warned
- Invalid keys return helpful error message
- Duplicate enrollments prevented
- Selection required warnings

### API Error Handling
- Service layer exceptions caught
- User-friendly error messages displayed
- No stack traces shown to user
- Graceful degradation

### Database Errors
- Connection issues handled
- Transaction rollback on failure
- Error messages provided
- User guided to next action

## Testing the App

### Test Scenario 1: Happy Path
1. Start app
2. See enrolled classes
3. Enter valid enrollment key
4. Enroll successfully
5. New course appears in list
6. Click "Go to Class"
7. View course details
8. Back to dashboard

### Test Scenario 2: Error Handling
1. Enter empty enrollment key → Warning
2. Enter invalid key → Error
3. Click button without selection → Warning
4. Try to unenroll → Confirmation modal

### Test Scenario 3: State Persistence
1. Enroll in a course
2. Refresh browser (F5)
3. Enrollment still shows
4. Navigate to class details
5. Refresh page
6. State preserved

## Customization

### Modify Appearance
Edit color and styling in `page_dashboard()` and `page_class_details()` functions:
- Change button types: `type="primary"`, `type="secondary"`
- Modify styling with markdown bold/italic
- Adjust column ratios in `st.columns()`

### Change Loading Time
Edit `LOADING_DELAY` constant:
```python
LOADING_DELAY = 1.5  # Change to desired seconds
```

### Modify Messages
Edit message text in respective functions:
- `page_dashboard()`: Enrollment/unenroll messages
- `display_message()`: Message display formatting
- `set_message()`: Message storage logic

## Performance Notes

- Loads enrolled classes on startup
- Subsequent loads use session state cache
- Database queries are optimized with indexes
- Minimal API calls (only on user actions)
- Loading spinners provide visual feedback

## Browser Compatibility

- Chrome/Chromium: Full support
- Firefox: Full support
- Safari: Full support
- Edge: Full support
- Mobile browsers: Responsive layout

## Known Limitations

- Single student login (hardcoded)
- No user authentication (assumes logged in)
- SQLite only (not for production)
- No real-time notifications
- Single-browser session

## Future Enhancements

- Multi-user support with authentication
- Real-time enrollment notifications
- Course search and filtering
- Academic schedule visualization
- Integration with student email
- Course prerequisites validation
- Registration deadlines
- Wait list functionality

## Troubleshooting

### App won't start
- Check Python installation: `python --version`
- Verify Streamlit installed: `pip list | grep streamlit`
- Check port 8501 not in use

### Database errors
- Verify `enrollment_starter.py` was run
- Check `student_enrollment_practice.db` exists
- Verify read/write permissions on database file

### Session state issues
- Clear browser cache
- Close and reopen browser
- Restart Streamlit server

### Message not clearing
- Check `MESSAGE_DISPLAY_TIME` setting
- Verify system clock is correct
- Try manual dismiss button

## Support & Contact

For issues or questions:
1. Check this README
2. Review `streamlit_ui_plan.md` for design details
3. Check backend error messages
4. Review database directly with SQLite

## License

Educational project for MISY350 course

## Author

Created with Streamlit and Python
