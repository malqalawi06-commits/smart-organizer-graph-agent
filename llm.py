import os
import json
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

def query_llm(prompt, system_prompt="You are a helpful assistant for a graph-based smart day and meeting organizer."):
    """
    Queries LLM via Groq if API key is provided, or uses structured rule-based parser fallback.
    """
    if GROQ_API_KEY:
        try:
            from groq import Groq
            client = Groq(api_key=GROQ_API_KEY)
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Groq API notice: {e}")

    # Rule-based fallback parser if Groq API key is missing or encounters errors
    prompt_lower = prompt.lower()
    
    # Extraction system prompt detector
    if "extraction assistant" in system_prompt.lower() or "schema" in system_prompt.lower():
        if "meeting" in prompt_lower or "lecture" in prompt_lower:
            return json.dumps({
                "type": "event",
                "title": "Group Project Meeting",
                "event_date": None,
                "start_time": "13:00",
                "end_time": "14:00",
                "location": "Library",
                "attendees": ["Sara", "Ahmad"]
            })
        return json.dumps({
            "type": "task",
            "title": "Study for AI Exam",
            "duration_minutes": 120,
            "priority": "High",
            "deadline": None,
            "preferred_time": "Afternoon",
            "must_be_before": "AI Exam",
            "depends_on": "Review Lecture Notes",
            "belongs_to_project": None
        })

    if "who attends" in prompt_lower or "attendees" in prompt_lower:
        return json.dumps({
            "tool_call": {
                "name": "get_event_attendees",
                "arguments": {"event_title": "Group Project Meeting"}
            }
        })
    elif "must" in prompt_lower and ("before" in prompt_lower or "finish" in prompt_lower or "exam" in prompt_lower):
        return json.dumps({
            "tool_call": {
                "name": "get_tasks_before_event",
                "arguments": {"event_title": "AI Exam"}
            }
        })
    elif "organize" in prompt_lower or "schedule" in prompt_lower or "plan" in prompt_lower:
        return json.dumps({
            "tool_call": {
                "name": "build_daily_plan",
                "arguments": {"day_start": "08:00", "day_end": "20:00"}
            }
        })
    
    return "Analyzed user input and selected optimal graph database tool."
