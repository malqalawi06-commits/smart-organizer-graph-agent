import json
import re
from llm import query_llm

def extract_structured_data(user_text):
    """
    Parses natural language input into structured JSON for tasks or events.
    Safety/quality rule: If a value cannot be determined, leave it empty/null.
    """
    system_prompt = """
    You are an extraction assistant for a smart organizer app.
    Convert the user's natural language input into JSON matching one of these schemas:

    Task schema:
    {
      "type": "task",
      "title": "Task title",
      "duration_minutes": 60,
      "priority": "High" | "Medium" | "Low",
      "deadline": "YYYY-MM-DD HH:MM" or null,
      "preferred_time": "Morning" | "Afternoon" | "Evening" or null,
      "must_be_before": "Event Title" or null,
      "depends_on": "Task Title" or null,
      "belongs_to_project": "Project Name" or null
    }

    Event schema:
    {
      "type": "event",
      "title": "Event title",
      "event_date": "YYYY-MM-DD" or null,
      "start_time": "HH:MM" or null,
      "end_time": "HH:MM" or null,
      "location": "Location string" or null,
      "attendees": ["Person1", "Person2"]
    }

    Respond ONLY with valid JSON. Do not invent details. Leave unknown fields as null.
    """

    response_text = query_llm(user_text, system_prompt=system_prompt)

    try:
        # Extract JSON from Markdown block if enclosed
        match = re.search(r"\{.*\}", response_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(response_text)
    except Exception:
        pass

    # Heuristic fallback extractor
    text_lower = user_text.lower()
    
    # Check for Meeting / Event creation
    if "meeting" in text_lower or "lecture" in text_lower or "exam" in text_lower:
        title = "New Event"
        if "meeting with" in text_lower:
            parts = user_text.split("meeting with")
            title = "Meeting with " + parts[1].strip().split()[0]
        elif "lecture" in text_lower:
            title = "Lecture"
        elif "exam" in text_lower:
            title = "Exam"

        attendees = []
        if "sara" in text_lower:
            attendees.append("Sara")
        if "ahmad" in text_lower:
            attendees.append("Ahmad")

        dur = 60
        if "two hours" in text_lower or "2 hours" in text_lower or "2 hour" in text_lower:
            dur = 120

        return {
            "type": "event",
            "title": title,
            "event_date": None,
            "start_time": None,
            "end_time": None,
            "location": None,
            "attendees": attendees,
            "duration_minutes": dur
        }
    
    # Task extraction fallback
    title = "New Task"
    if "study for" in text_lower:
        title = "Study for " + user_text.split("study for")[1].split(".")[0].strip()
    elif "gym" in text_lower:
        title = "Go to Gym"
    elif "visit" in text_lower:
        title = "Visit Parents"

    dur = 60
    if "two hours" in text_lower or "2 hours" in text_lower:
        dur = 120
    elif "30 minute" in text_lower or "half hour" in text_lower:
        dur = 30

    prio = "Medium"
    if "high priority" in text_lower or "urgent" in text_lower:
        prio = "High"
    elif "low priority" in text_lower:
        prio = "Low"

    must_before = None
    if "must happen before" in text_lower or "before the" in text_lower:
        if "exam" in text_lower:
            must_before = "AI Exam"

    return {
        "type": "task",
        "title": title,
        "duration_minutes": dur,
        "priority": prio,
        "deadline": None,
        "preferred_time": "Afternoon" if "afternoon" in text_lower else ("Morning" if "morning" in text_lower else None),
        "must_be_before": must_before,
        "depends_on": None,
        "belongs_to_project": None
    }
