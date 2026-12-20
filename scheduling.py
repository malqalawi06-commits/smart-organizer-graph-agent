from datetime import datetime, timedelta

def calculate_end_time(start_time_str, duration_minutes):
    """
    Given start_time_str e.g. "14:00" and duration in minutes (e.g. 90),
    returns end_time_str e.g. "15:30".
    """
    dt = datetime.strptime(start_time_str, "%H:%M")
    end_dt = dt + timedelta(minutes=int(duration_minutes))
    return end_dt.strftime("%H:%M")


def time_to_minutes(time_str):
    h, m = map(int, time_str.split(":"))
    return h * 60 + m


def minutes_to_time(minutes):
    h = minutes // 60
    m = minutes % 60
    return f"{h:02d}:{m:02d}"


def check_time_conflict(start1, end1, start2, end2):
    """
    Returns True if time range (start1, end1) overlaps with (start2, end2).
    """
    s1, e1 = time_to_minutes(start1), time_to_minutes(end1)
    s2, e2 = time_to_minutes(start2), time_to_minutes(end2)
    return max(s1, s2) < min(e1, e2)


def get_free_slots(events, day_start="08:00", day_end="20:00"):
    """
    Calculates free time slots between day_start and day_end given fixed events.
    Returns list of dicts: [{"start": "08:00", "end": "10:00", "duration": 120}, ...]
    """
    d_start = time_to_minutes(day_start)
    d_end = time_to_minutes(day_end)

    busy = []
    for ev in events:
        s_str = ev.get("start_time") or ev.get("scheduled_start")
        e_str = ev.get("end_time") or ev.get("scheduled_end")
        if s_str and e_str:
            s_min = max(d_start, time_to_minutes(s_str))
            e_min = min(d_end, time_to_minutes(e_str))
            if s_min < e_min:
                busy.append((s_min, e_min))

    busy.sort(key=lambda x: x[0])

    merged_busy = []
    for b in busy:
        if not merged_busy:
            merged_busy.append(b)
        else:
            last_s, last_e = merged_busy[-1]
            if b[0] < last_e:
                merged_busy[-1] = (last_s, max(last_e, b[1]))
            else:
                merged_busy.append(b)

    free_slots = []
    curr = d_start
    for s_min, e_min in merged_busy:
        if curr < s_min:
            free_slots.append({
                "start": minutes_to_time(curr),
                "end": minutes_to_time(s_min),
                "duration": s_min - curr
            })
        curr = max(curr, e_min)

    if curr < d_end:
        free_slots.append({
            "start": minutes_to_time(curr),
            "end": minutes_to_time(d_end),
            "duration": d_end - curr
        })

    return free_slots


def priority_value(priority):
    p = str(priority).strip().capitalize()
    if p == "High":
        return 3
    elif p == "Medium":
        return 2
    elif p == "Low":
        return 1
    return 0


def build_daily_plan(tasks, events, day_start="08:00", day_end="20:00", dependencies_map=None, must_before_map=None):
    """
    Builds a deterministic proposed daily schedule combining fixed events and unscheduled tasks.
    Returns a sorted list of scheduled items:
    [
        {"type": "Event", "title": "...", "start": "10:00", "end": "12:00", ...},
        {"type": "Task", "title": "...", "start": "08:00", "end": "09:20", ...}
    ]
    """
    plan = []

    # Add fixed events to plan
    for ev in events:
        plan.append({
            "type": "Event",
            "title": ev["title"],
            "start": ev["start_time"],
            "end": ev["end_time"],
            "location": ev.get("location", ""),
            "status": ev.get("status", "Scheduled")
        })

    # Sort tasks by priority (High first), then duration
    sorted_tasks = sorted(
        tasks,
        key=lambda t: (-priority_value(t.get("priority", "Medium")), t.get("duration_minutes", 60))
    )

    free_slots = get_free_slots(events, day_start, day_end)

    for task in sorted_tasks:
        dur = int(task.get("duration_minutes", 60))
        placed = False

        # Attempt to fit in available free slots
        for slot in free_slots:
            slot_start = time_to_minutes(slot["start"])
            slot_end = time_to_minutes(slot["end"])
            
            if slot["duration"] >= dur:
                start_min = slot_start
                end_min = start_min + dur

                # Respect preferred_time if specified
                pref = str(task.get("preferred_time", "")).lower()
                if "morning" in pref and slot_start >= time_to_minutes("12:00"):
                    continue
                if "afternoon" in pref and (slot_start < time_to_minutes("12:00") or slot_start >= time_to_minutes("17:00")):
                    continue
                if "evening" in pref and slot_start < time_to_minutes("17:00"):
                    continue

                scheduled_start = minutes_to_time(start_min)
                scheduled_end = minutes_to_time(end_min)

                plan.append({
                    "type": "Task",
                    "title": task["title"],
                    "start": scheduled_start,
                    "end": scheduled_end,
                    "duration_minutes": dur,
                    "priority": task.get("priority", "Medium"),
                    "status": "Scheduled"
                })

                # Update free slot remaining time
                slot["start"] = scheduled_end
                slot["duration"] -= dur
                placed = True
                break

        # Fallback if preferred_time constraint prevented placement
        if not placed:
            for slot in free_slots:
                if slot["duration"] >= dur:
                    start_min = time_to_minutes(slot["start"])
                    end_min = start_min + dur
                    scheduled_start = minutes_to_time(start_min)
                    scheduled_end = minutes_to_time(end_min)

                    plan.append({
                        "type": "Task",
                        "title": task["title"],
                        "start": scheduled_start,
                        "end": scheduled_end,
                        "duration_minutes": dur,
                        "priority": task.get("priority", "Medium"),
                        "status": "Scheduled"
                    })

                    slot["start"] = scheduled_end
                    slot["duration"] -= dur
                    placed = True
                    break

    plan.sort(key=lambda item: time_to_minutes(item["start"]))
    return plan
