from graph_database import get_all_tasks, get_all_events
from scheduling import build_daily_plan, check_time_conflict

tasks = get_all_tasks()
events = get_all_events()

print("--- TESTING AUTOMATIC DAILY PLANNER ---")
daily_plan = build_daily_plan(tasks, events, day_start="08:00", day_end="20:00")

print("\nPROPOSED DAILY PLAN:")
print("-" * 50)
for item in daily_plan:
    print(f"[{item['type']}] {item['start']} - {item['end']}: {item['title']}")
print("-" * 50)

# Check no task overlaps fixed events
event_ranges = [(e["start_time"], e["end_time"]) for e in events]
task_items = [i for i in daily_plan if i["type"] == "Task"]

has_overlap = False
for t in task_items:
    for e_start, e_end in event_ranges:
        if check_time_conflict(t["start"], t["end"], e_start, e_end):
            print(f"CONFLICT DETECTED! Task {t['title']} ({t['start']}-{t['end']}) overlaps Event ({e_start}-{e_end})")
            has_overlap = True

if not has_overlap:
    print("\nSUCCESS: No task overlaps fixed events!")
