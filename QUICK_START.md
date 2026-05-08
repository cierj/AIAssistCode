# Streamlit App - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Streamlit 1.28+ (version 1.57.0 confirmed working)

### Installation

```bash
# Navigate to project directory
cd ai-assisted-coding-project-enrollment-manager

# Install dependencies (if not already installed)
pip install streamlit

# Initialize database (run once)
python enrollment_starter.py

# Start the app
streamlit run app.py
```

The app will open in your browser at: **http://localhost:8501**

---

## 📱 User Interface Overview

### Dashboard Page (Main)

```
┌─────────────────────────────────────────────────────────┐
│                Student Course Planner                   │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  📚 Enrolled Classes        │    🔑 Course Enrollment    │
│  ─────────────────────      │    ────────────────────    │
│  ┌──────────────────────┐   │    [Enrollment Key Input]  │
│  │ MISY350 - Python... │   │    [Enroll Button]         │
│  │ Dr. Rivera           │   │                            │
│  │ Status: Enrolled ✓   │   │    📖 Go to Class          │
│  │ [Select Button]      │   │    ──────────────────      │
│  └──────────────────────┘   │    [Select Dropdown]       │
│                             │    [Go Button]             │
│  ┌──────────────────────┐   │                            │
│  │ DATA210 - Data S...  │   │    ❌ Unenroll             │
│  │ Prof. Morgan         │   │    ──────────────          │
│  │ Status: Enrolled ✓   │   │    [Select Dropdown]       │
│  │ [Select Button]      │   │    [Unenroll Button]       │
│  └──────────────────────┘   │                            │
│                             └────────────────────────────┘
│  (No more classes)
│
└─────────────────────────────────────────────────────────┘
```

### Class Details Page

```
┌─────────────────────────────────────────────────────────┐
│  ◄ Back  │  MISY350 - Python for Business Analytics    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Course ID: MISY350                              │  │
│  │  Course Name: Python for Business Analytics      │  │
│  │  Instructor: Dr. Rivera                          │  │
│  │  Enrollment Status: Enrolled ✓                   │  │
│  │  Enrollment Date: 2026-05-08                     │  │
│  └──────────────────────────────────────────────────┘  │
│                                                          │
│  [Back to Dashboard]  [Refresh]                         │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## 💾 Session State Data

The app maintains a complete state structure that persists across refreshes:

```python
# User Information
st.session_state.user_id           # "u100"
st.session_state.user_email        # "maya.patel@example.edu"
st.session_state.user_name         # "Maya Patel"
st.session_state.user_role         # "student"

# Navigation
st.session_state.current_page      # "dashboard" or "class_details"
st.session_state.selected_course_id # Currently viewed course

# Data
st.session_state.enrolled_classes  # List of enrolled courses
st.session_state.available_courses # All courses in system
st.session_state.course_history    # All enrollments (including unenrolled)

# UI Interactions
st.session_state.enrollment_key_input        # Current text input value
st.session_state.selected_class_for_action   # Dropdown selection

# Messages
st.session_state.last_message      # {"type": "success|warning|error", "text": str}
st.session_state.message_timestamp # When message was created

# Modals
st.session_state.show_unenroll_confirmation  # Boolean
st.session_state.unenroll_candidate          # Course data for unenroll

# Loading
st.session_state.is_loading        # Reserved for future use
```

**Key Benefit**: All data persists when you close/reopen the browser or refresh the page!

---

## 🎯 User Workflows

### Workflow 1: View Enrolled Classes
1. Open app → Dashboard displays
2. See list of enrolled classes on left
3. Each class shows:
   - Course ID and Name
   - Instructor
   - Enrollment status
   - Select button

### Workflow 2: Enroll in a New Course
1. Find the "Course Enrollment" section (right side)
2. Enter enrollment key (e.g., "DATA210-SPRING")
3. Click "Enroll" button
4. Loading spinner appears (1.5 seconds)
5. Success message displays
6. New course appears in enrolled list
7. Input field clears automatically

**Messages**:
- ✅ Success: "Successfully enrolled in [Course Name]!"
- ⚠️ Warning: "Please enter an enrollment key"
- ❌ Error: "No course found with key: [KEY]"

### Workflow 3: View Course Details
1. Click "Select" next to any enrolled course
2. Course is highlighted in blue
3. Go to "Go to Class" section (right side)
4. Course should be visible in dropdown
5. Click "Go to Class" button
6. Loading spinner (1.5 seconds)
7. Navigates to Class Details page
8. Shows course information
9. Click "Back to Dashboard" to return

### Workflow 4: Unenroll from a Course
1. Go to "Unenroll" section (right side)
2. Select a course from dropdown
3. Click "Unenroll" button (red)
4. **Confirmation modal appears** with warning
5. Review course name in warning
6. Click "Confirm Unenroll" to proceed
   - Loading spinner (1.5 seconds)
   - Success message displays
   - Course removed from list
   - Database updated (soft-unenroll)
7. Or click "Cancel" to go back

**Note**: Soft-unenroll means the record stays in the database with status="unenrolled" (not deleted)

### Workflow 5: Page Refresh
1. Enroll in a course → Dashboard updates
2. Press F5 to refresh browser
3. **Data is still there!** Session state persists
4. All selections and messages preserved
5. Navigation state remembered

---

## 📊 Message Types & Auto-Clear

### Success Messages (Green)
- Display for 4 seconds, then auto-clear
- "Successfully enrolled in Python for Business Analytics!"
- "Successfully unenrolled from Data Storytelling"
- Manual dismiss button available (✕)

### Warning Messages (Yellow)
- Display for 4 seconds, then auto-clear
- "Please enter an enrollment key"
- "Please select a class first"
- "You are already enrolled in this course"

### Error Messages (Red)
- Display for 4 seconds, then auto-clear
- "No course found with key: BADKEY"
- "Invalid enrollment key or course not found"
- "Failed to unenroll. Please try again."

---

## ⏱️ Loading Indicators

Every operation that involves the database has a loading spinner:

- **Enrollment**: 1.5 second spinner + "Loading..."
- **Go to Class**: 1.5 second spinner + "Loading..."
- **Unenroll**: 1.5 second spinner + "Loading..."

The artificial delay makes the app feel more natural and responsive.

---

## 🔐 State Persistence Examples

### Example 1: Page Refresh
```
Before:  Enrolled in MISY350, DATA210
Action:  Press F5 (browser refresh)
After:   Still enrolled in MISY350, DATA210
         State preserved!
```

### Example 2: Navigation
```
Before:  On Dashboard
Action:  Click "Go to Class"
         Page loads Class Details
         Refresh page while on Class Details
After:   Still on Class Details page
         Same course selected
         All data intact!
```

### Example 3: Close & Reopen
```
Before:  Enrolled in WEB220, selected MISY350
Action:  Close browser completely
         Wait 5 minutes
         Reopen browser & revisit app
After:   Still enrolled in WEB220
         MISY350 still selected
         All messages cleared
         Scrolling position reset
```

---

## 🐛 Troubleshooting

### App won't start
```bash
# Check Streamlit version
streamlit --version  # Should be 1.28+

# Reinstall Streamlit
pip install --upgrade streamlit

# Try running directly
python -m streamlit run app.py
```

### "No module named 'enrollment_service'"
```bash
# Ensure you're in the project directory
cd ai-assisted-coding-project-enrollment-manager

# Run from this directory:
streamlit run app.py
```

### Database errors
```bash
# Reinitialize the database
python enrollment_starter.py

# This will:
# - Create tables if needed
# - Seed sample courses
# - Seed sample enrollments
```

### Messages not clearing
- Refresh the page
- Clear browser cache
- Restart Streamlit server

### Session state lost
- Streamlit persists state automatically
- Only lost if:
  - Browser session ends
  - All browser tabs closed
  - Session cleared manually

---

## 🎨 Customization

### Change Loading Time
Edit `LOADING_DELAY` in `app.py`:
```python
LOADING_DELAY = 1.5  # seconds
```

### Change Message Duration
Edit `MESSAGE_DISPLAY_TIME` in `app.py`:
```python
MESSAGE_DISPLAY_TIME = 4  # seconds
```

### Change Student
Edit `CURRENT_STUDENT` in `app.py`:
```python
CURRENT_STUDENT = {
    "user_id": "u100",
    "name": "Maya Patel",
    "email": "maya.patel@example.edu",
}
```

### Change Button Text
Edit button labels in `page_dashboard()` function:
```python
st.button("Enroll", use_container_width=True, type="primary")
st.button("Go to Class", use_container_width=True, type="primary")
st.button("Unenroll", use_container_width=True, type="secondary")
```

---

## 📚 Data Flow Diagram

```
┌─────────────────────────────────────────────────┐
│          User Interaction (Streamlit)           │
├─────────────────────────────────────────────────┤
│ • Click buttons                                 │
│ • Type in inputs                                │
│ • Select from dropdowns                         │
│ • Navigate between pages                        │
└──────────────────┬──────────────────────────────┘
                   │
                   ↓
        ┌──────────────────────┐
        │ st.session_state     │
        │ (State Management)   │
        ├──────────────────────┤
        │ • Stores all data    │
        │ • Persists across    │
        │   refreshes          │
        │ • Updates on actions │
        └──────────┬───────────┘
                   │
                   ↓
        ┌──────────────────────┐
        │ enrollment_service   │
        │ (Business Logic)     │
        ├──────────────────────┤
        │ • Validates input    │
        │ • Processes enrolls  │
        │ • Handles unenroll   │
        │ • Calculates summary │
        └──────────┬───────────┘
                   │
                   ↓
        ┌──────────────────────┐
        │ enrollment_db        │
        │ (Database Layer)     │
        ├──────────────────────┤
        │ • Executes queries   │
        │ • Manages database   │
        │ • Returns data       │
        └──────────┬───────────┘
                   │
                   ↓
        ┌──────────────────────┐
        │ SQLite Database      │
        │ (Persistent Storage) │
        ├──────────────────────┤
        │ • courses table      │
        │ • enrollments table  │
        └──────────────────────┘
```

---

## 🔄 State Update Cycle

```
1. User Action (click, type, select)
   ↓
2. Streamlit Event Handler
   ↓
3. Update st.session_state
   ↓
4. Call Backend Service
   ↓
5. Service validates & processes
   ↓
6. Database updated
   ↓
7. Reload data into session_state
   ↓
8. Display message
   ↓
9. st.rerun() triggers re-render
   ↓
10. UI updates with new state
   ↓
11. User sees result
```

---

## ✅ Quick Test Checklist

- [ ] App starts without errors
- [ ] Dashboard shows enrolled classes
- [ ] Can enter enrollment key
- [ ] Enroll button works (shows loading, then success)
- [ ] New course appears in list
- [ ] Can select a course
- [ ] Go to Class button works
- [ ] Class Details page displays info
- [ ] Back button returns to Dashboard
- [ ] Can select course for unenroll
- [ ] Unenroll shows confirmation
- [ ] Confirm unenroll works
- [ ] Course removed from list
- [ ] Page refresh preserves data
- [ ] Messages auto-clear after 4 seconds
- [ ] Error messages display correctly

---

## 🎓 Learning Features

This app demonstrates:

✅ **Streamlit State Management**
- Session state persistence
- Multi-page routing
- State-based navigation

✅ **Clean Architecture**
- Separation of concerns (UI, Business, Data)
- Layered approach
- Service pattern

✅ **UX/UI Design**
- Message system
- Loading indicators
- Confirmation dialogs
- Responsive layout

✅ **Error Handling**
- Input validation
- Try/except blocks
- User-friendly messages

✅ **Data Persistence**
- SQLite database
- Soft deletes (unenroll)
- Historical records

✅ **Python Best Practices**
- Type hints
- Docstrings
- Function organization
- Clear naming

---

## 📞 Support

For issues:
1. Check the `APP_README.md` for detailed documentation
2. Review `streamlit_ui_plan.md` for design details
3. Check backend files: `enrollment_service.py`, `enrollment_db.py`
4. Verify database: `python enrollment_starter.py`
5. Check browser console for errors (F12)

---

**Ready to use! Run:** `streamlit run app.py`
