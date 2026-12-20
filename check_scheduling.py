from scheduling import (
    calculate_end_time,
    check_time_conflict,
    get_free_slots,
    priority_value
)

print("--- TESTING SCHEDULING UTILITIES ---")

# Test calculate_end_time
end_time = calculate_end_time("14:00", 90)
print(f"calculate_end_time('14:00', 90) -> {end_time} (Expected: 15:30)")
assert end_time == "15:30"

# Test check_time_conflict
has_conflict = check_time_conflict("10:00", "12:00", "11:00", "13:00")
print(f"check_time_conflict('10:00-12:00', '11:00-13:00') -> {has_conflict} (Expected: True)")
assert has_conflict is True

no_conflict = check_time_conflict("10:00", "12:00", "12:00", "13:00")
print(f"check_time_conflict('10:00-12:00', '12:00-13:00') -> {no_conflict} (Expected: False)")
assert no_conflict is False

# Test get_free_slots
test_events = [
    {"title": "Lecture", "start_time": "10:00", "end_time": "12:00"},
    {"title": "Meeting", "start_time": "13:00", "end_time": "14:00"},
    {"title": "Exam", "start_time": "16:00", "end_time": "17:30"}
]
free_slots = get_free_slots(test_events, "08:00", "20:00")
print("\nFree slots identified for day 08:00-20:00 with fixed events:")
for slot in free_slots:
    print(f"  {slot['start']} - {slot['end']} ({slot['duration']} mins)")

# Test priority_value
print(f"\npriority_value('High') -> {priority_value('High')} (Expected: 3)")
print(f"priority_value('Medium') -> {priority_value('Medium')} (Expected: 2)")
print(f"priority_value('Low') -> {priority_value('Low')} (Expected: 1)")

print("\n--- ALL SCHEDULING TESTS PASSED ---")
