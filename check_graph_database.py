from datetime import date, timedelta
from graph_database import (
    get_all_tasks,
    get_all_events,
    get_all_people,
    get_all_projects,
    get_task,
    create_task,
    update_task,
    delete_task,
    get_event,
    create_event,
    update_event,
    delete_event,
    get_person_events,
    get_tasks_before_event,
    get_task_dependencies,
    get_project_tasks,
    get_high_priority_tasks,
    get_events_for_date,
    get_tasks_for_date,
    get_event_attendees
)

tomorrow = (date.today() + timedelta(days=1)).isoformat()

print("\n==============================")
print("1. ALL TASKS (With Status & Schedule)")
print("==============================")
tasks = get_all_tasks()
for task in tasks:
    print(task)

print("\n==============================")
print("2. TASK & EVENT CRUD TEST")
print("==============================")
print("Original task:", get_task("Go to Gym"))
updated_task = update_task(
    title="Go to Gym",
    duration_minutes=90,
    priority="High",
    deadline="",
    preferred_time="After 18:00",
    status="Pending"
)
print("Updated task:", updated_task)

# Temporary task delete test
create_task("Temp Task", 15, "Low")
print("Temp task created:", get_task("Temp Task") is not None)
delete_task("Temp Task")
print("Temp task deleted:", get_task("Temp Task") is None)

# Temporary event delete test
create_event("Temp Event", tomorrow, "18:00", "19:00", "Home")
print("Temp event created:", get_event("Temp Event") is not None)
delete_event("Temp Event")
print("Temp event deleted:", get_event("Temp Event") is None)

print("\n==============================")
print("3. USEFUL GRAPH QUERIES")
print("==============================")
print("\nHIGH PRIORITY TASKS:")
for t in get_high_priority_tasks():
    print(t)

print(f"\nEVENTS FOR DATE ({tomorrow}):")
for e in get_events_for_date(tomorrow):
    print(e)

print("\nGROUP MEETING ATTENDEES:")
for p in get_event_attendees("Group Project Meeting"):
    print(p)

print("\nALL PEOPLE:")
for p in get_all_people():
    print(p)

print("\nALL PROJECTS:")
for pr in get_all_projects():
    print(pr)