# Enrollment Structure Analysis

## Overall Codebase Analysis

The codebase is currently procedural, with functions handling database operations, business logic, and some utility tasks. It lacks class-based organization, which is intentional as per the starter file comments. The code focuses on student enrollment behavior using SQLite, with enrollment keys and soft unenroll functionality.

Key architectural issues:
- Global constants mixed with functions
- Database connection logic scattered
- Business logic (enrollment operations) directly coupled with data access
- No separation of concerns between data layer, service layer, and presentation layer
- Hard-coded sample data and current student

The code is well-structured for a starter, with clear function names and docstrings, but needs refactoring into classes as mentioned in the comments.

## Method Map

Below is an analysis of each function/constant in the codebase. For each item, I assess:
- **Location Guess**: Whether it's currently in the right place (Yes/No)
- **Task Level**: Single Task, Mixed (Same Layer), Mixed (Cross Layer)
- **State/Data**: Self-Contained, Reads Global State, Requires Passing State
- **Future Design**: Where it should belong in a layered architecture

### Constants and Global Data

#### DB_PATH, SNAPSHOT_PATH
- **Location Guess**: Yes (top-level constants)
- **Task Level**: N/A (constants)
- **State/Data**: Self-Contained
- **Future Design**: Constants/Config
- **Comparison to User**: Matches - Database, Mixed (Same Layer), Reads Global State, Constants/Config

#### CURRENT_STUDENT
- **Location Guess**: No (should be passed or configured)
- **Task Level**: N/A
- **State/Data**: Reads Global State
- **Future Design**: Constants/Config or injected dependency
- **Comparison to User**: Matches - Database, Mixed (Same Layer), Reads Global State, Constants/Config

#### STATUS_ENROLLED, STATUS_UNENROLLED
- **Location Guess**: Yes
- **Task Level**: N/A
- **State/Data**: Self-Contained
- **Future Design**: Constants/Config
- **Comparison to User**: Included in statuses

#### AVAILABLE_COURSE_KEYS
- **Location Guess**: No (sample data, should be in database or config)
- **Task Level**: N/A
- **State/Data**: Reads Global State
- **Future Design**: Database seeding or config
- **Comparison to User**: Matches - Database, Single Task, Reads Global State, Constants/Config

#### SAMPLE_ENROLLMENTS
- **Location Guess**: No (sample data for seeding)
- **Task Level**: N/A
- **State/Data**: Reads Global State
- **Future Design**: Database seeding
- **Comparison to User**: Not explicitly listed, but similar to AVAILABLE_COURSE_KEYS

### Database Functions

#### connect()
- **Location Guess**: Yes (utility function)
- **Task Level**: Single Task
- **State/Data**: Self-Contained
- **Future Design**: Database Class
- **Comparison to User**: Matches - Database, Single Task, Self-Contained, Constants/Config (though user said Constants/Config, I think Database Class is more appropriate)

#### create_tables()
- **Location Guess**: Yes (database setup)
- **Task Level**: Mixed (Same Layer) - creates multiple tables
- **State/Data**: Self-Contained
- **Future Design**: Database Class
- **Comparison to User**: Matches - Database, Mixed (Same Layer), Self-Contained, Constants/Config (again, Database Class better)

#### seed_sample_data()
- **Location Guess**: Yes (database initialization)
- **Task Level**: Mixed (Same Layer) - seeds courses and enrollments
- **State/Data**: Self-Contained
- **Future Design**: Database Class
- **Comparison to User**: Matches - Database, Mixed (Same Layer), Self-Contained, Constants/Config

#### rows_to_dicts()
- **Location Guess**: Yes (utility)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Utility/Helper Class
- **Comparison to User**: Not listed separately

### Query Functions

#### get_available_course_keys()
- **Location Guess**: No (business logic mixed with data access)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State (implicitly uses connection)
- **Future Design**: Database Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Database Class

#### get_course_by_key()
- **Location Guess**: No (business logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Database Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Database Class

#### get_student_enrollments()
- **Location Guess**: No (service logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Service Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Database Class (user said Database, but Service makes more sense for business logic)

#### get_student_enrollment_history()
- **Location Guess**: No (service logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Service Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Database Class

#### get_student_course_record()
- **Location Guess**: No (service logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Service Class
- **Comparison to User**: Not listed separately, but similar to others

#### get_all_enrollment_records()
- **Location Guess**: No (service logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Service Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Service Class (user said Service Class)

### Business Logic Functions

#### enroll_with_key()
- **Location Guess**: No (cross-layer logic)
- **Task Level**: Mixed (Cross Layer) - validation, lookup, and persistence
- **State/Data**: Requires Passing State
- **Future Design**: Needs Splitting (validation in service, persistence in database)
- **Comparison to User**: Matches - Service, Mixed (Cross Layer), Requires Passing State, Needs Splitting

#### soft_unenroll_student()
- **Location Guess**: No (service logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Service Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Service Class

#### get_student_summary()
- **Location Guess**: No (service logic)
- **Task Level**: Single Task
- **State/Data**: Requires Passing State
- **Future Design**: Service Class
- **Comparison to User**: Matches - Service, Single Task, Requires Passing State, Service Class

### Utility/Export Functions

#### export_database_snapshot()
- **Location Guess**: No (mixed concerns)
- **Task Level**: Mixed (Same Layer) - queries and file I/O
- **State/Data**: Requires Passing State
- **Future Design**: Needs Splitting (query in service/database, export in separate utility)
- **Comparison to User**: Matches - Mixed, Mixed (Same Layer), Requires Passing State, Needs Splitting

### Main/Test Function

#### main()
- **Location Guess**: Yes (entry point)
- **Task Level**: Single Task (test runner)
- **State/Data**: Self-Contained
- **Future Design**: Test/Runner script
- **Comparison to User**: Matches - Service, Single Task, Self-Contained, Constants/Config (though Test/Runner is more accurate)

## Comparison Summary

Your analysis largely aligns with mine, with a few differences:

1. **Database functions**: You classified them as "Database" but with "Constants/Config" future design. I think "Database Class" is more appropriate for future design, as these are database operations that should be encapsulated.

2. **Query functions**: You put most as "Service" with "Database Class" future design. I differentiated - pure data access queries should go to Database Class, while business logic queries (like filtering enrolled only) should go to Service Class.

3. **enroll_with_key**: Perfect match on needing splitting.

4. **SQLite operations**: You marked as "Mixed" but I didn't analyze individual SQL statements separately.

5. **Main runner**: You said "Service" but it's really a test/demo function.

Overall, your categorization shows good understanding of the layered architecture needed. The main refinement is distinguishing between data access (Database Class) and business logic (Service Class) for the query functions.

## Recommended Refactoring Steps

1. Create a `DatabaseManager` class for all database operations (connect, create_tables, seed, queries)
2. Create an `EnrollmentService` class for business logic (enrollment operations, summaries)
3. Move constants to a config module or class
4. Separate export functionality into a utility
5. Make the main function a proper test/demo runner

This would achieve the separation mentioned in the file comments: group into EnrollmentManager class, then separate service and database layers.