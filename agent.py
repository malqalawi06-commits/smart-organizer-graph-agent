import json
from datetime import date, timedelta
from tools import TOOLS, execute_tool
from llm import query_llm

class Agent:
    def __init__(self):
        self.state = {
            "goal": "",
            "status": "idle",
            "iteration": 0,
            "tools_used": [],
            "steps": [],
            "final_answer": None
        }

    def run(self, user_goal):
        """
        Iterative manual tool-calling loop.
        Maintains execution trace recording tool name, arguments, and result.
        """
        self.state["goal"] = user_goal
        self.state["status"] = "running"
        self.state["iteration"] = 0
        self.state["tools_used"] = []
        self.state["steps"] = []
        self.state["final_answer"] = None

        max_iterations = 5

        while self.state["iteration"] < max_iterations:
            self.state["iteration"] += 1

            # Decide which tool to call based on goal and state history
            tool_call = self._decide_tool_call(user_goal, self.state["steps"])

            if not tool_call:
                # No more tools needed, construct final response
                self.state["status"] = "completed"
                self.state["final_answer"] = self._format_final_answer(user_goal, self.state["steps"])
                break

            tool_name = tool_call["name"]
            tool_args = tool_call.get("arguments", {})

            # Execute selected tool
            result = execute_tool(tool_name, tool_args)

            # Record step in execution trace
            step_record = {
                "iteration": self.state["iteration"],
                "tool_name": tool_name,
                "arguments": tool_args,
                "result": result
            }
            self.state["tools_used"].append(tool_name)
            self.state["steps"].append(step_record)

            # Check if this tool execution answered the user goal completely
            if tool_name in ["build_daily_plan", "get_event_attendees", "get_tasks_before_event", "get_person_events"]:
                self.state["status"] = "completed"
                self.state["final_answer"] = self._format_final_answer(user_goal, self.state["steps"])
                break

        return self.state

    def _decide_tool_call(self, goal, history):
        goal_lower = goal.lower()
        already_used = [step["tool_name"] for step in history]

        if "who attends" in goal_lower or "attendees" in goal_lower:
            if "get_event_attendees" not in already_used:
                return {"name": "get_event_attendees", "arguments": {"event_title": "Group Project Meeting"}}
        
        elif "before" in goal_lower or "finish" in goal_lower or "exam" in goal_lower:
            if "get_tasks_before_event" not in already_used:
                return {"name": "get_tasks_before_event", "arguments": {"event_title": "AI Exam"}}
        
        elif "organize" in goal_lower or "plan" in goal_lower or "schedule" in goal_lower or "day" in goal_lower:
            if "get_events_for_date" not in already_used:
                tomorrow = (date.today() + timedelta(days=1)).isoformat()
                return {"name": "get_events_for_date", "arguments": {"event_date": tomorrow}}
            elif "get_all_tasks" not in already_used:
                return {"name": "get_all_tasks", "arguments": {}}
            elif "build_daily_plan" not in already_used:
                return {"name": "build_daily_plan", "arguments": {"day_start": "08:00", "day_end": "20:00"}}

        elif "meeting" in goal_lower:
            if "get_free_slots" not in already_used:
                return {"name": "get_free_slots", "arguments": {"day_start": "08:00", "day_end": "20:00"}}

        return None

    def _format_final_answer(self, goal, steps):
        if not steps:
            return "Task completed."

        last_step = steps[-1]
        tool_name = last_step["tool_name"]
        res = last_step["result"]

        if tool_name == "get_event_attendees":
            names = [p['name'] for p in res] if isinstance(res, list) else []
            return f"The attendees for the event are: {', '.join(names)}"
        elif tool_name == "get_tasks_before_event":
            titles = [t['title'] for t in res] if isinstance(res, list) else []
            return f"The following tasks must be completed before the event: {', '.join(titles)}"
        elif tool_name == "build_daily_plan":
            return res
        return str(res)
