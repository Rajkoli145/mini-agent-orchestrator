# Mini Agent Orchestrator

A lightweight agent that takes a plain English request, figures 
out what needs to happen, and executes it step by step — 
with built-in guardrails that stop execution if anything fails.

---

## What it does

You send something like:

> "Check availability for a hotel tomorrow and book it, 
then notify raj@gmail.com"

The agent reads that, breaks it into tasks, runs them in order, 
and returns exactly what happened at each step. If something 
fails midway — like a booking API timing out — it stops right 
there and doesn't send a fake confirmation.

---

## Architecture

Three moving parts:

**Planner** — the brain. Takes your message, sends it to 
Groq's LLaMA 3.1 model, gets back a structured task list.

**Orchestrator** — the manager. Runs each task one by one. 
After every task it checks — did that succeed? If not, 
stops immediately. That's the guardrail.

**Tools** — the hands. Five mock async functions that 
simulate real API calls with realistic delays and failure rates.

---

## Tools

| Tool | What it does | Failure rate |
|------|-------------|--------------|
| check_availability | Checks if a service is available | 20% |
| book_service | Books any service, returns a booking ID | 15% |
| cancel_booking | Cancels a booking by ID | 20% |
| process_refund | Processes refund after cancellation | 0% |
| send_notification | Sends email, SMS or WhatsApp notification | 0% |

---

## Architectural Decisions

**State**
The agent is stateless by design. Each request is fully 
self-contained — the planner generates a fresh task list, 
the orchestrator runs it, and the result is returned immediately. 
No database, no session, no memory between requests. 
This keeps it simple and horizontally scalable.

**Async tasks**
Every tool is an async function using asyncio.sleep to simulate 
real API latency. FastAPI runs the full pipeline asynchronously — 
meaning the server never blocks while waiting for a tool to respond. 
In production you'd swap the sleeps with real async HTTP calls 
and the behaviour stays identical.

**LLM unreliability**
Groq doesn't always return a clean JSON array. Sometimes it wraps 
the tasks in a "tasks" key, sometimes it adds extra text around 
the JSON. The planner handles this with defensive parsing — it 
tries direct JSON parse first, then attempts to extract a JSON 
array from anywhere in the response, then validates each task 
individually. If the LLM returns garbage, the agent returns an 
empty task list gracefully instead of crashing. 

## Setup
```bash
# Clone and install
git clone https://github.com/Rajkoli145/mini-agent-orchestrator
cd mini-agent-orchestrator
pip install -r requirements.txt

# Add your Groq API key
export GROQ_API_KEY=your_key_here

# Run
uvicorn main:app --reload
```

Then open `http://127.0.0.1:8000/docs` and try it.

---

## Example inputs
```json
{
  "message": "Check hotel availability for tomorrow and 
  book it then notify raj@gmail.com"
}
```
```json
{
  "message": "Cancel booking BK-4821 and process a 
  refund of $150 then send me a WhatsApp notification"
}
```

---

## Why tasks stop on failure

Each task depends on the previous one. There's no point 
sending a booking confirmation if the booking failed. 
The orchestrator checks success after every single tool call 
and stops immediately if something goes wrong — no silent 
failures, no misleading responses.

---

## Tech

- Python + FastAPI
- Groq API (llama-3.1-8b-instant)
- No LangChain — built from scratch