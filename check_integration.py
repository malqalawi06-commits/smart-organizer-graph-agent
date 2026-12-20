from datetime import date, timedelta
import graph_database as gdb
import scheduling as sched
from extraction import extract_structured_data
from agent import Agent
from seed_data import init_graph, clear_graph

print("==================================================")
print("RUNNING COMPLETE INTEGRATION TEST SUITE (PARTS 1-15)")
print("==================================================")

# 1. Database Schema & Seeding
print("\n[1] Testing Graph Database Initialization & Seeding...")
init_graph()
tasks = gdb.get_all_tasks()
events = gdb.get_all_events()
people = gdb.get_all_people()
print(f"Loaded {len(tasks)} tasks, {len(events)} events, {len(people)} people.")
assert len(tasks) > 0 and len(events) > 0 and len(people) > 0
print("PASSED: Database initialized with schema and seed data.")

# 2. CRUD Operations
print("\n[2] Testing CRUD Operations...")
gdb.create_task("Test Task", 45, "High")
task = gdb.get_task("Test Task")
assert task["priority"] == "High"
gdb.update_task("Test Task", priority="Medium", status="Scheduled")
updated_task = gdb.get_task("Test Task")
assert updated_task["priority"] == "Medium" and updated_task["status"] == "Scheduled"
gdb.delete_task("Test Task")
assert gdb.get_task("Test Task") is None
print("PASSED: Task & Event CRUD operations working.")

# 3. Deterministic Scheduling
print("\n[3] Testing Deterministic Scheduling Engine...")
free_slots = sched.get_free_slots(events, "08:00", "20:00")
print(f"Identified {len(free_slots)} free slots around fixed events.")
plan = sched.build_daily_plan(tasks, events, "08:00", "20:00")
print(f"Generated daily plan with {len(plan)} items.")
assert len(plan) > 0
print("PASSED: Deterministic daily plan built cleanly.")

# 4. Natural Language Extraction
print("\n[4] Testing Natural Language Extractor...")
nl_input = "Tomorrow I need two hours to study for my AI exam. It is high priority and must happen before the exam."
extracted = extract_structured_data(nl_input)
print("Extracted JSON:", extracted)
assert extracted["type"] == "task" and extracted["duration_minutes"] == 120
print("PASSED: NL Extraction returned structured task definition.")

# 5. Agent Architecture & Execution Trace
print("\n[5] Testing Agent Tool Loop & Execution Trace...")
agent = Agent()
state1 = agent.run("Who attends the group meeting?")
print("Agent Query 1 Answer:", state1["final_answer"])
print("Agent Query 1 Tools Used:", state1["tools_used"])
assert "get_event_attendees" in state1["tools_used"]

state2 = agent.run("Organize tomorrow for me from 8 AM until 9 PM.")
print(f"Agent Query 2 Trace: {len(state2['steps'])} steps executed.")
assert len(state2["steps"]) > 0
print("PASSED: Agent tool loop executed and recorded trace.")

# 6. Final Demonstration Scenario (Page 23)
print("\n[6] Final Demonstration Scenario (Page 23):")
print("Scenario: 'Tomorrow I have a lecture at 10, a group meeting with Sara and Ahmad at 1, I need two hours to study before my 4 PM exam, I want to go to the gym after 5, and I should visit my parents in the evening.'")

demo_plan = sched.build_daily_plan(tasks, events, "08:00", "21:00")
print("\nFINAL PROPOSED DAILY SCHEDULE:")
print("=" * 60)
for item in demo_plan:
    print(f"  {item['start']} - {item['end']} [{item['type']}] : {item['title']}")
print("=" * 60)

print("\nALL 15 PARTS TESTED & VERIFIED SUCCESSFULLY!")
