from datetime import date, timedelta

from graph_database import (
    init_graph,
    clear_graph,
    create_person,
    create_project,
    create_task,
    create_event,
    person_attends_event,
    task_must_be_before,
    task_depends_on,
    task_belongs_to_project
)


tomorrow = (
    date.today()
    + timedelta(days=1)
).isoformat()


print("Creating graph structure...")

init_graph()


print("Removing previous example data...")

clear_graph()


# ===================================
# PEOPLE
# ===================================

create_person(
    "Me",
    "student@example.com"
)

create_person(
    "Sara",
    "sara@example.com"
)

create_person(
    "Ahmad",
    "ahmad@example.com"
)


# ===================================
# PROJECT
# ===================================

create_project(
    "University Group Project"
)


# ===================================
# TASKS
# ===================================

create_task(
    title="Review Lecture Notes",
    duration_minutes=45,
    priority="Medium",
    deadline=tomorrow + " 14:00",
    preferred_time="Morning"
)


create_task(
    title="Study for AI Exam",
    duration_minutes=120,
    priority="High",
    deadline=tomorrow + " 16:00",
    preferred_time="Afternoon"
)


create_task(
    title="Prepare Group Meeting",
    duration_minutes=30,
    priority="High",
    deadline=tomorrow + " 13:00",
    preferred_time="Morning"
)


create_task(
    title="Go to Gym",
    duration_minutes=60,
    priority="Medium",
    deadline="",
    preferred_time="After 17:00"
)


create_task(
    title="Visit Parents",
    duration_minutes=120,
    priority="High",
    deadline="",
    preferred_time="Evening"
)


# ===================================
# EVENTS
# ===================================

create_event(
    title="AI Lecture",
    event_date=tomorrow,
    start_time="10:00",
    end_time="12:00",
    location="University"
)


create_event(
    title="Group Project Meeting",
    event_date=tomorrow,
    start_time="13:00",
    end_time="14:00",
    location="University Library"
)


create_event(
    title="AI Exam",
    event_date=tomorrow,
    start_time="16:00",
    end_time="17:30",
    location="Exam Hall"
)


# ===================================
# PEOPLE ATTEND EVENTS
# ===================================

person_attends_event(
    "Me",
    "AI Lecture"
)

person_attends_event(
    "Me",
    "Group Project Meeting"
)

person_attends_event(
    "Me",
    "AI Exam"
)

person_attends_event(
    "Sara",
    "Group Project Meeting"
)

person_attends_event(
    "Ahmad",
    "Group Project Meeting"
)


# ===================================
# TASK BEFORE EVENT
# ===================================

task_must_be_before(
    "Study for AI Exam",
    "AI Exam"
)

task_must_be_before(
    "Prepare Group Meeting",
    "Group Project Meeting"
)


# ===================================
# TASK DEPENDENCY
# ===================================

task_depends_on(
    "Study for AI Exam",
    "Review Lecture Notes"
)


# ===================================
# PROJECT CONNECTION
# ===================================

task_belongs_to_project(
    "Prepare Group Meeting",
    "University Group Project"
)


print("\nGraph created successfully.")