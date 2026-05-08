# Streamlit UI Plan: Student Course Enrollment App

## Overview
A two-page Streamlit application for college students to manage course enrollment. Assumes user is already authenticated. Uses `st.session_state` to maintain state across navigation and page refreshes.

---

## Session State Structure

### Core User Data
```
st.session_state = {
    # User Information
    'user_id': str,              # Current logged-in student ID
    'user_email': str,           # Current student email
    'user_name': str,            # Current student name
    'user_role': str,            # Role verification ("student")
    
    # Navigation & UI State
    'current_page': str,         # "dashboard" or "class_details"
    'selected_course_id': str,   # Which course is selected for details page
    
    # Class Data
    'enrolled_classes': list,    # List of enrolled course dicts
    'available_courses': list,   # All courses available in system
    'course_history': list,      # Full enrollment history (all statuses)
    
    # UI Interactions
    'selected_class_for_action': str,  # Which class selected in dropdown
    'enrollment_key_input': str,       # Current value of enrollment key input
    
    # Messages & Feedback
    'last_message': dict,        # {"type": "success|warning|error", "text": str}
    'message_timestamp': float,  # When message was set (for auto-clearing)
    
    # Modal/Dialog States
    'show_unenroll_confirmation': bool,  # Show confirm dialog
    'unenroll_candidate': dict,          # Course to unenroll from
    
    # Loading States
    'is_loading': bool,          # Global loading state
}
```

---

## Page Structure

### Page 1: Dashboard (Main Interface)
**Route**: Default page / "dashboard"

#### Layout Structure
```
┌─────────────────────────────────────────────────────────┐
│          Student Course Planner (Title)                 │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────┐  │  ┌────────────────────────┐   │
│  │                  │  │  │  Course Enrollment     │   │
│  │  Enrolled        │  │  │  ────────────────────  │   │
│  │  Classes List    │  │  │  [Enrollment Key Box]  │   │
│  │  ────────────────│  │  │  [Enroll Button]       │   │
│  │  ✓ Class A       │  │  │                        │   │
│  │  ✓ Class B       │  │  ├────────────────────────┤   │
│  │  ✓ Class C       │  │  │  Go to Class           │   │
│  │                  │  │  │  ────────────────────  │   │
│  │ (Click to select)│  │  │  [Select Dropdown]     │   │
│  │                  │  │  │  [Go Button]           │   │
│  │                  │  │  │                        │   │
│  │                  │  │  ├────────────────────────┤   │
│  │                  │  │  │  Unenroll              │   │
│  │                  │  │  │  ────────────────────  │   │
│  │                  │  │  │  [Select Dropdown]     │   │
│  │                  │  │  │  [Unenroll Button]     │   │
│  └──────────────────┘  │  └────────────────────────┘   │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

#### Left Section: Enrolled Classes
- **Component**: Vertical list of enrolled classes
- **Display Format**: 
  - Course ID + Course Name
  - Instructor name
  - Enrollment status badge (green "Enrolled")
  - Click to select (updates session state)
- **Data Source**: `st.session_state.enrolled_classes`
- **Interaction**: Click highlights selected class
- **State Updates**: Sets `st.session_state.selected_class_for_action`

#### Right Section - Part 1: Course Enrollment
- **Title**: "Course Enrollment"
- **Components**:
  1. Text input for enrollment key
  2. Button: "Enroll" (primary action)
- **State**:
  - Input updates: `st.session_state.enrollment_key_input`
  - On click: 
    - Show loading state (1-2 second artificial delay)
    - Call `EnrollmentService.enroll_student()`
    - Update `st.session_state.enrolled_classes`
    - Set success/error message
- **Validation**:
  - Empty key warning: "Please enter an enrollment key"
  - Invalid key error: "No course found with this key"
  - Already enrolled warning: "You are already enrolled in this course"
- **Message Types**:
  - ✅ Success: "Successfully enrolled in [Course Name]!"
  - ⚠️ Warning: "You are already enrolled in this course"
  - ❌ Error: "Invalid enrollment key or course not found"

#### Right Section - Part 2: Go to Class
- **Title**: "Go to Class"
- **Components**:
  1. Dropdown: Select from enrolled classes
  2. Button: "Go to Class"
- **State**:
  - Dropdown updates: `st.session_state.selected_class_for_action`
  - On click:
    - Set `st.session_state.selected_course_id` = selected course
    - Change page: `st.session_state.current_page = "class_details"`
    - Show loading state (1-2 second delay)
    - Trigger page refresh
- **Validation**:
  - ⚠️ "Please select a class first"
- **Message Types**:
  - ✅ "Opening [Course Name]..."

#### Right Section - Part 3: Unenroll
- **Title**: "Unenroll"
- **Components**:
  1. Dropdown: Select from enrolled classes
  2. Button: "Unenroll" (danger/red color)
- **Interaction**:
  - First click: Show confirmation modal
    - Modal text: "Are you sure you want to unenroll from [Course Name]? This action cannot be undone."
    - Set: `st.session_state.show_unenroll_confirmation = True`
    - Set: `st.session_state.unenroll_candidate = {course_data}`
  - Confirm click in modal:
    - Show loading state (1-2 second delay)
    - Call `EnrollmentService.unenroll_student()`
    - Update database record (status = "unenrolled")
    - Update: `st.session_state.enrolled_classes` (remove course)
    - Clear confirmation modal
    - Set success message
    - Clear enrollment key input
- **Validation**:
  - ⚠️ "Please select a class first"
- **Message Types**:
  - ✅ Success: "Successfully unenrolled from [Course Name]"
  - ❌ Error: "Failed to unenroll. Please try again."

#### Message Display Area
- **Position**: Top of page (sticky/fixed)
- **Display Logic**:
  - Only show if `st.session_state.last_message` exists
  - Color coded:
    - Green (#00C878) for success
    - Yellow (#FFB82E) for warning
    - Red (#FF6B6B) for error
  - Auto-clear after 4 seconds (using timestamp)
  - Dismiss button to clear manually
- **Content**: `st.session_state.last_message['text']`

---

### Page 2: Class Details
**Route**: "class_details" page
**Trigger**: After enrolling OR clicking "Go to Class"

#### Layout Structure
```
┌─────────────────────────────────────────────────────────┐
│  ◄ Back to Dashboard  │  [Course Name] Details        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Course ID: MISY350                                     │
│  Course Name: Python for Business Analytics             │
│  Instructor: Dr. Rivera                                 │
│  Status: Enrolled ✓                                     │
│  Enrollment Date: 2026-05-08                            │
│                                                          │
│  [Back to Dashboard Button] [Refresh]                   │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

#### Components
- **Back Button**: 
  - Text: "◄ Back to Dashboard"
  - On click: `st.session_state.current_page = "dashboard"`
- **Course Information** (read-only display):
  - Course ID
  - Course Name
  - Instructor
  - Enrollment Status
  - Date Enrolled (from database `enrolled_at` field)
- **Action Buttons**:
  - "Back to Dashboard" (primary)
  - "Refresh" (secondary)
- **Data Source**: `st.session_state.selected_course_id` to get course data from `enrolled_classes`

#### Interactions
- Back button: Navigate to dashboard, update `current_page`
- Refresh button: Reload enrollment data from database
- Page load: Auto-fetch latest data for selected course

---

## Data Flow & State Management

### On App Startup
1. Initialize default session state if not exists
2. Check user role (assume already logged in)
3. Load `CURRENT_STUDENT` data from backend
4. Set `user_id`, `user_email`, `user_name`
5. Fetch enrolled classes via `EnrollmentService.get_dashboard(user_id)`
6. Set initial page to "dashboard"

### On Page Load (Every Refresh)
1. Check `st.session_state.current_page`
2. If "dashboard": Render dashboard page
3. If "class_details": Render class details page
4. Auto-clear messages older than 4 seconds

### Enrollment Flow
1. User enters enrollment key
2. Click "Enroll" button
3. Set `is_loading = True`, show spinner
4. Wait 1-2 seconds (artificial delay)
5. Call `EnrollmentService.enroll_student(user_id, email, key)`
6. On success:
   - Update `enrolled_classes`
   - Set message (success)
   - Clear input field
   - Set `is_loading = False`
7. On error:
   - Set message (error)
   - Set `is_loading = False`
   - Keep input field intact

### Class Selection Flow
1. User selects class from dropdown
2. Updates `selected_class_for_action`
3. User clicks button:
   - "Go to Class": Set `selected_course_id`, change page, load details
   - "Unenroll": Show confirmation modal

### Unenroll Flow
1. User selects class from "Unenroll" dropdown
2. Click unenroll button
3. Show confirmation modal with class name
4. User confirms:
   - Set `is_loading = True`, show spinner
   - Wait 1-2 seconds
   - Call `EnrollmentService.unenroll_student(user_id, course_id)`
   - On success:
     - Update `enrolled_classes` (remove course)
     - Set message (success)
     - Clear dropdowns
     - Set `is_loading = False`
     - Close modal
5. User cancels:
   - Close modal
   - Clear state

---

## Technical Implementation Details

### Imports & Setup
- `import streamlit as st`
- `import time` (for delays)
- `import enrollment_service` (from refactored backend)
- `import enrollment_db` (for database operations)

### Session State Initialization Function
```python
def init_session_state():
    """Initialize session state with defaults"""
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "dashboard"
    if 'user_id' not in st.session_state:
        st.session_state.user_id = CURRENT_STUDENT['user_id']
    if 'enrolled_classes' not in st.session_state:
        st.session_state.enrolled_classes = []
    # ... initialize all other keys
```

### Message Display Function
```python
def display_message():
    """Show message if exists and not expired"""
    if st.session_state.get('last_message'):
        if time.time() - st.session_state.get('message_timestamp', 0) < 4:
            # Show appropriate message box
        else:
            st.session_state.last_message = None
```

### Loading Spinner Function
```python
def simulate_loading(seconds=1.5):
    """Show loading spinner with delay"""
    with st.spinner("Loading..."):
        time.sleep(seconds)
```

### Confirmation Dialog Function
```python
def show_unenroll_confirmation():
    """Modal for unenroll confirmation"""
    if st.session_state.show_unenroll_confirmation:
        with st.container():
            st.warning("Are you sure?")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Confirm Unenroll"):
                    # Do unenroll
            with col2:
                if st.button("Cancel"):
                    st.session_state.show_unenroll_confirmation = False
```

---

## User Flows & Scenarios

### Scenario 1: First Time Visit
1. App loads dashboard
2. Shows enrolled classes (if any)
3. User sees enrollment key input ready
4. All three sections visible

### Scenario 2: Enroll in New Course
1. User enters valid enrollment key (e.g., "DATA210-SPRING")
2. Clicks "Enroll"
3. Loading spinner appears (1.5 sec)
4. Success message: "Successfully enrolled in Data Storytelling!"
5. New course appears in left panel
6. Input clears

### Scenario 3: Navigate to Class Details
1. User selects class from dropdown
2. Clicks "Go to Class"
3. Loading spinner (1.5 sec)
4. Page changes to class details
5. Shows course information
6. Back button available

### Scenario 4: Unenroll from Course
1. User selects class from unenroll dropdown
2. Clicks "Unenroll" button (red)
3. Confirmation modal appears
4. User confirms
5. Loading spinner (1.5 sec)
6. Success message: "Successfully unenrolled from [Course]"
7. Course removed from list
8. Database record updated (status = "unenrolled")

### Scenario 5: Invalid Enrollment Key
1. User enters "BADKEY"
2. Clicks "Enroll"
3. Error message: "No course found with key: BADKEY"
4. Input remains for correction
5. User can retry

### Scenario 6: Page Refresh
1. User closes browser tab or refreshes page
2. Session state persists (Streamlit default)
3. All data intact
4. Navigation state preserved

---

## Message Categories & Behaviors

### Success Messages (Green)
- "Successfully enrolled in [Course Name]!"
- "Successfully unenrolled from [Course Name]"
- "Opening [Course Name]..."

### Warning Messages (Yellow)
- "Please enter an enrollment key"
- "Please select a class first"
- "You are already enrolled in this course"

### Error Messages (Red)
- "No course found with key: [KEY]"
- "Invalid enrollment key or course not found"
- "Failed to unenroll. Please try again."
- "An error occurred. Please contact support."

### Auto-Clear Behavior
- Display for 4 seconds
- Manual dismiss button available
- Automatically clear on new action

---

## State Variables Quick Reference

| Variable | Type | Purpose | Updates |
|----------|------|---------|---------|
| `current_page` | str | Navigation state | On button clicks |
| `selected_course_id` | str | Which course viewing | On "Go to Class" |
| `selected_class_for_action` | str | Dropdown selection | On dropdown change |
| `enrolled_classes` | list | Display list | On enroll/unenroll |
| `enrollment_key_input` | str | Input field value | On text input |
| `last_message` | dict | Current message | On action complete |
| `show_unenroll_confirmation` | bool | Modal visibility | On button clicks |
| `user_id` | str | Current student | On init |
| `is_loading` | bool | Loading state | On button clicks |

---

## Component Hierarchy & Rendering Logic

```
App Entry Point
├─ Initialize Session State
├─ Load User Data
├─ Display Message Box (if exists)
├─ Route to Page
│  ├─ If "dashboard"
│  │  ├─ Display Title
│  │  ├─ Create Two-Column Layout
│  │  │  ├─ Left: Enrolled Classes List
│  │  │  └─ Right: Three Sections
│  │  │     ├─ Course Enrollment Section
│  │  │     ├─ Go to Class Section
│  │  │     └─ Unenroll Section
│  │  └─ Show Confirmation Modal (if active)
│  │
│  └─ If "class_details"
│     ├─ Display Back Button
│     ├─ Display Course Details
│     └─ Display Action Buttons
```

---

## Performance & UX Considerations

- **Artificial Delays**: 1-2 seconds to feel more natural than instant
- **Spinners**: Visual feedback during operations
- **Color Coding**: Instant recognition of message type
- **Dropdowns**: Prevents accidental clicks (vs buttons)
- **Confirmation Modal**: Prevents accidental unenroll
- **Session State**: No data loss on refresh
- **Auto-clear Messages**: Prevents UI clutter
- **Clear Button Naming**: "Course Enrollment", "Go to Class", "Unenroll"

---

## Summary: What Gets Built

1. **Main Dashboard** (Page 1)
   - Title: "Student Course Planner"
   - Left panel: List of enrolled courses
   - Right panel: 3 functional sections
   - Message display at top
   - Confirmation modal for unenroll

2. **Class Details** (Page 2)
   - Course information display
   - Back button
   - Refresh button

3. **State Management**
   - Session state initialization
   - State persistence across page refresh
   - State updates on all interactions

4. **Error Handling**
   - Input validation
   - API error handling
   - User-friendly error messages
   - Confirmation before destructive actions

5. **UX Features**
   - Loading spinners
   - Auto-clearing messages
   - Color-coded feedback
   - Responsive layout
   - Confirmation dialogs
