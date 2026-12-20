import graph_database as gdb
import scheduling as sched

TOOLS = [
    {
        "name": "get_all_tasks",
        "description": "Retrieves all tasks stored in the graph database.",
        "parameters": {}
    },
    {
        "name": "get_events_for_date",
        "description": "Retrieves all events scheduled for a specific date (YYYY-MM-DD).",
        "parameters": {"event_date": "string"}
    },
    {
        "name": "get_tasks_before_event",
        "description": "Retrieves tasks that MUST happen before a specified event.",
        "parameters": {"event_title": "string"}
    },
    {
        "name": "get_task_dependencies",
        "description": "Retrieves tasks that a specified task depends on.",
        "parameters": {"task_title": "string"}
    },
    {
        "name": "get_person_events",
        "description": "Retrieves all events attended by a specific person.",
        "parameters": {"person_name": "string"}
    },
    {
        "name": "get_event_attendees",
        "description": "Retrieves all attendees for a given event.",
        "parameters": {"event_title": "string"}
    },
    {
        "name": "create_task",
        "description": "Creates a new task in the graph database.",
        "parameters": {
            "title": "string",
            "duration_minutes": "integer",
            "priority": "string",
            "deadline": "string",
            "preferred_time": "string"
        }
    },
    {
        "name": "create_event",
        "description": "Creates a new event in the graph database.",
        "parameters": {
            "title": "string",
            "event_date": "string",
            "start_time": "string",
            "end_time": "string",
            "location": "string"
        }
    },
    {
        "name": "get_free_slots",
        "description": "Calculates free time windows for a day given fixed events.",
        "parameters": {
            "day_start": "string",
            "day_end": "string"
        }
    },
    {
        "name": "check_time_conflict",
        "description": "Checks if two time periods overlap.",
        "parameters": {
            "start1": "string",
            "end1": "string",
            "start2": "string",
            "end2": "string"
        }
    },
    {
        "name": "build_daily_plan",
        "description": "Generates an automatic daily schedule combining fixed events and tasks.",
        "parameters": {
            "day_start": "string",
            "day_end": "string"
        }
    }
]

def execute_tool(tool_name, tool_args):
    """
    Executes the specified Python tool function and returns a JSON-serializable output.
    """
    try:
        if tool_name == "get_all_tasks":
            return gdb.get_all_tasks()
        elif tool_name == "get_events_for_date":
            date_val = tool_args.get("event_date")
            if not date_val:
                from datetime import date, timedelta
                date_val = (date.today() + timedelta(days=1)).isoformat()
            return gdb.get_events_for_date(date_val)
        elif tool_name == "get_tasks_before_event":
            return gdb.get_tasks_before_event(tool_args.get("event_title", ""))
        elif tool_name == "get_task_dependencies":
            return gdb.get_task_dependencies(tool_args.get("task_title", ""))
        elif tool_name == "get_person_events":
            return gdb.get_person_events(tool_args.get("person_name", ""))
        elif tool_name == "get_event_attendees":
            return gdb.get_event_attendees(tool_args.get("event_title", ""))
        elif tool_name == "create_task":
            return gdb.create_task(
                title=tool_args.get("title"),
                duration_minutes=tool_args.get("duration_minutes", 60),
                priority=tool_args.get("priority", "Medium"),
                deadline=tool_args.get("deadline", ""),
                preferred_time=tool_args.get("preferred_time", "")
            )
        elif tool_name == "create_event":
            return gdb.create_event(
                title=tool_args.get("title"),
                event_date=tool_args.get("event_date", ""),
                start_time=tool_args.get("start_time", ""),
                end_time=tool_args.get("end_time", ""),
                location=tool_args.get("location", "")
            )
        elif tool_name == "get_free_slots":
            events = gdb.get_all_events()
            day_start = tool_args.get("day_start", "08:00")
            day_end = tool_args.get("day_end", "20:00")
            return sched.get_free_slots(events, day_start, day_end)
        elif tool_name == "check_time_conflict":
            return sched.check_time_conflict(
                tool_args.get("start1"),
                tool_args.get("end1"),
                tool_args.get("start2"),
                tool_args.get("end2")
            )
        elif tool_name == "build_daily_plan":
            tasks = gdb.get_all_tasks()
            events = gdb.get_all_events()
            day_start = tool_args.get("day_start", "08:00")
            day_end = tool_args.get("day_end", "20:00")
            return sched.build_daily_plan(tasks, events, day_start, day_end)
        else:
            return f"Error: Unknown tool {tool_name}"
    except Exception as e:
        return f"Error executing {tool_name}: {str(e)}"
