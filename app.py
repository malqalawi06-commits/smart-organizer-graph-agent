import os
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash

import graph_database as gdb
import scheduling as sched
from visualize_graph import generate_graph_image
from extraction import extract_structured_data
from agent import Agent

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32).hex()

# In-memory storage for unapproved proposals (Part 14)
CURRENT_PROPOSAL = None
EXTRACTION_DRAFT = None
LAST_AGENT_STATE = None


@app.route("/")
def index():
    tasks = gdb.get_all_tasks()
    events = gdb.get_all_events()
    people = gdb.get_all_people()
    projects = gdb.get_all_projects()

    return render_template(
        "index.html",
        tasks=tasks,
        events=events,
        people=people,
        projects=projects,
        proposal=CURRENT_PROPOSAL,
        extraction=EXTRACTION_DRAFT,
        agent_state=LAST_AGENT_STATE
    )


@app.route("/tasks/add", methods=["POST"])
def add_task():
    title = request.form.get("title")
    duration = request.form.get("duration_minutes", 60)
    priority = request.form.get("priority", "Medium")
    deadline = request.form.get("deadline", "")
    preferred_time = request.form.get("preferred_time", "")

    if title:
        gdb.create_task(
            title=title,
            duration_minutes=int(duration),
            priority=priority,
            deadline=deadline,
            preferred_time=preferred_time
        )

        # Handle Optional Relationships (Part 7)
        depends_on_task = request.form.get("depends_on")
        if depends_on_task:
            gdb.task_depends_on(title, depends_on_task)

        must_before_event = request.form.get("must_before")
        if must_before_event:
            gdb.task_must_be_before(title, must_before_event)

        belongs_to_project = request.form.get("belongs_to_project")
        if belongs_to_project:
            gdb.task_belongs_to_project(title, belongs_to_project)

    return redirect(url_for("index"))


@app.route("/tasks/update/<title>", methods=["POST"])
def update_task_route(title):
    duration = request.form.get("duration_minutes")
    priority = request.form.get("priority")
    deadline = request.form.get("deadline")
    preferred_time = request.form.get("preferred_time")
    status = request.form.get("status")

    gdb.update_task(
        title=title,
        duration_minutes=duration,
        priority=priority,
        deadline=deadline,
        preferred_time=preferred_time,
        status=status
    )
    return redirect(url_for("index"))


@app.route("/tasks/delete/<title>", methods=["POST"])
def delete_task_route(title):
    gdb.delete_task(title)
    return redirect(url_for("index"))


@app.route("/events/add", methods=["POST"])
def add_event():
    title = request.form.get("title")
    event_date = request.form.get("event_date")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location", "")
    attendees = request.form.getlist("attendees")

    if title and event_date and start_time and end_time:
        gdb.create_event(
            title=title,
            event_date=event_date,
            start_time=start_time,
            end_time=end_time,
            location=location
        )
        for person in attendees:
            gdb.person_attends_event(person, title)

    return redirect(url_for("index"))


@app.route("/events/update/<title>", methods=["POST"])
def update_event_route(title):
    event_date = request.form.get("event_date")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    status = request.form.get("status")

    gdb.update_event(
        title=title,
        event_date=event_date,
        start_time=start_time,
        end_time=end_time,
        location=location,
        status=status
    )
    return redirect(url_for("index"))


@app.route("/events/delete/<title>", methods=["POST"])
def delete_event_route(title):
    gdb.delete_event(title)
    return redirect(url_for("index"))


@app.route("/relationships/add", methods=["POST"])
def add_relationship():
    rel_type = request.form.get("rel_type")
    if rel_type == "DEPENDS_ON":
        gdb.task_depends_on(request.form.get("task1"), request.form.get("task2"))
    elif rel_type == "MUST_BEFORE":
        gdb.task_must_be_before(request.form.get("task"), request.form.get("event"))
    elif rel_type == "BELONGS_TO":
        gdb.task_belongs_to_project(request.form.get("task"), request.form.get("project"))
    elif rel_type == "ATTENDS":
        gdb.person_attends_event(request.form.get("person"), request.form.get("event"))

    return redirect(url_for("index"))


@app.route("/graph")
def graph_view():
    image_path = generate_graph_image(os.path.join(app.root_path, "static", "graph.png"))
    return render_template("graph.html")


@app.route("/ask", methods=["POST"])
def ask_organizer():
    global EXTRACTION_DRAFT
    user_prompt = request.form.get("user_prompt", "")
    if user_prompt:
        EXTRACTION_DRAFT = extract_structured_data(user_prompt)
    return redirect(url_for("index"))


@app.route("/confirm_nlp", methods=["POST"])
def confirm_nlp():
    global EXTRACTION_DRAFT
    action = request.form.get("action")

    if action == "confirm" and EXTRACTION_DRAFT:
        item_type = EXTRACTION_DRAFT.get("type")
        if item_type == "task":
            gdb.create_task(
                title=EXTRACTION_DRAFT.get("title", "New Task"),
                duration_minutes=EXTRACTION_DRAFT.get("duration_minutes", 60),
                priority=EXTRACTION_DRAFT.get("priority", "Medium"),
                deadline=EXTRACTION_DRAFT.get("deadline") or "",
                preferred_time=EXTRACTION_DRAFT.get("preferred_time") or ""
            )
            if EXTRACTION_DRAFT.get("must_be_before"):
                gdb.task_must_be_before(EXTRACTION_DRAFT["title"], EXTRACTION_DRAFT["must_be_before"])
        elif item_type == "event":
            tomorrow = (date.today() + timedelta(days=1)).isoformat()
            gdb.create_event(
                title=EXTRACTION_DRAFT.get("title", "New Event"),
                event_date=EXTRACTION_DRAFT.get("event_date") or tomorrow,
                start_time=EXTRACTION_DRAFT.get("start_time") or "14:00",
                end_time=EXTRACTION_DRAFT.get("end_time") or "15:00",
                location=EXTRACTION_DRAFT.get("location") or "Office"
            )
            for person in EXTRACTION_DRAFT.get("attendees", []):
                gdb.person_attends_event(person, EXTRACTION_DRAFT["title"])

    EXTRACTION_DRAFT = None
    return redirect(url_for("index"))


@app.route("/plan", methods=["POST"])
def plan_day():
    global CURRENT_PROPOSAL
    day_start = request.form.get("day_start", "08:00")
    day_end = request.form.get("day_end", "20:00")

    tasks = gdb.get_all_tasks()
    events = gdb.get_all_events()

    proposal_plan = sched.build_daily_plan(tasks, events, day_start, day_end)
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    CURRENT_PROPOSAL = {
        "date": tomorrow,
        "day_start": day_start,
        "day_end": day_end,
        "plan": proposal_plan
    }
    return redirect(url_for("index"))


@app.route("/replan", methods=["POST"])
def replan_day():
    global CURRENT_PROPOSAL
    constraint = request.form.get("constraint", "")
    day_start = request.form.get("day_start", "08:00")
    day_end = request.form.get("day_end", "20:00")

    # Parse constraint adjustments
    if "10" in constraint and ("before" in constraint or "after" in constraint):
        day_start = "10:00"
    if "7" in constraint and "gym" in constraint:
        gdb.update_task("Go to Gym", preferred_time="Evening")

    tasks = gdb.get_all_tasks()
    events = gdb.get_all_events()

    proposal_plan = sched.build_daily_plan(tasks, events, day_start, day_end)
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    CURRENT_PROPOSAL = {
        "date": tomorrow,
        "day_start": day_start,
        "day_end": day_end,
        "plan": proposal_plan,
        "constraint": constraint
    }
    return redirect(url_for("index"))


@app.route("/approve_plan", methods=["POST"])
def approve_plan():
    global CURRENT_PROPOSAL
    if CURRENT_PROPOSAL:
        target_date = CURRENT_PROPOSAL["date"]
        for item in CURRENT_PROPOSAL["plan"]:
            if item["type"] == "Task":
                gdb.update_task(
                    title=item["title"],
                    status="Scheduled",
                    scheduled_date=target_date,
                    scheduled_start=item["start"],
                    scheduled_end=item["end"]
                )
    CURRENT_PROPOSAL = None
    return redirect(url_for("index"))


@app.route("/cancel_plan", methods=["POST"])
def cancel_plan():
    global CURRENT_PROPOSAL
    CURRENT_PROPOSAL = None
    return redirect(url_for("index"))


@app.route("/agent_action", methods=["POST"])
def agent_action():
    global LAST_AGENT_STATE
    goal = request.form.get("agent_goal", "")
    if goal:
        agent = Agent()
        LAST_AGENT_STATE = agent.run(goal)
    return redirect(url_for("index"))


if __name__ == "__main__":
    generate_graph_image(os.path.join(app.root_path, "static", "graph.png"))
    app.run(debug=True, use_reloader=False, port=5000)
