# Smart Organizer: Graph-Based Day Planner

A student day and meeting planner that stores tasks, events, people and projects in a **graph database (Kùzu)**. It uses an LLM to turn plain-English requests into structured tasks and events, then builds a daily plan without time conflicts. You approve the plan before it is saved.

> Built during the Agentic AI course at HTU.

![Example graph](docs/graph-example.png)

## Problem

A to-do list can't express *"study for the exam **before** the exam"* or *"this task **depends on** that one."* A graph can. This project stores those relationships directly and uses them when scheduling.

## Key features

- **Graph data model** (Kùzu): `Person`, `Task`, `Event` and `Project` nodes, linked by `ATTENDS`, `MUST_BEFORE`, `DEPENDS_ON` and `BELONGS_TO` edges.
- **Natural-language input**: the LLM (Groq, `llama-3.1-8b-instant`) turns text such as *"Study for the AI exam for 2 hours tomorrow morning, high priority"* into a JSON task or event. You confirm it before it is saved.
- **Scheduling engine**: finds free slots, detects time conflicts, and builds a daily plan ordered by priority, deadline and preferred time of day. You can also re-plan.
- **Approval step**: proposed plans are shown first and only saved when you approve them.
- **Agent loop with a trace**: a loop with at most 5 iterations calls graph and scheduling tools and records every step. *Note: the agent picks tools with **keyword rules**, not the LLM. The LLM is used for natural-language extraction.*
- **Graph visualization**: NetworkX and Matplotlib render the current graph as an image.
- Full create/edit/delete for tasks, events and relationships through the web UI.

## Tech stack

Python · Flask · Kùzu (embedded graph DB, Cypher) · Groq API · NetworkX · Matplotlib

## Project structure

```
smart-organizer-graph-agent/
├── app.py                  # Flask routes: CRUD, NL input, planning, approval
├── graph_database.py       # Kùzu schema and Cypher queries
├── scheduling.py           # free slots, conflict detection, daily plan builder
├── extraction.py           # LLM text → structured task/event JSON
├── agent.py                # tool loop with execution trace
├── tools.py                # tools available to the agent
├── llm.py                  # Groq client
├── seed_data.py            # creates the schema and example data
├── visualize_graph.py      # renders the graph to static/graph.png
├── check_*.py              # manual check scripts (scheduling, planner, DB, integration)
├── templates/  docs/
├── requirements.txt
└── .env.example
```

## Setup

```bash
git clone https://github.com/<your-username>/smart-organizer-graph-agent.git
cd smart-organizer-graph-agent
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # then add your GROQ_API_KEY
python seed_data.py             # creates the graph database with example data
```

## Usage

```bash
python app.py
```

Open <http://127.0.0.1:5000>, add tasks in plain English, then click **Plan my day**.

To run the scheduling checks: `python check_scheduling.py`

## Future improvements

- Let the LLM choose the agent's tools (function calling) instead of keyword rules
- Look up events by name instead of using fixed example titles in the agent
- Turn the check scripts into a pytest suite
- Calendar import/export (.ics)
