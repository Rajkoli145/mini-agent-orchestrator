import asyncio
import json
import os
from typing import Any

from groq import Groq


SYSTEM_PROMPT = (
    "You are an advanced task planner. Your job is to convert the user's natural language "
    "request into a structured JSON array of tasks. "
    "Execute all logical steps needed to fulfill the request. "
    "Each task must follow this schema exactly: "
    '{"tool": "tool_name", "args": {...}}. '
    "You have access to the following FIVE tools:\n"
    "1. check_availability(service_type: str, date: str) -> Check if a service (hotel, flight, etc.) is available.\n"
    "2. book_service(service_type: str, details: str) -> Book a service and receive a booking_id.\n"
    "3. cancel_booking(booking_id: str) -> Cancel an existing booking.\n"
    "4. process_refund(booking_id: str, amount: float) -> Process a refund after a cancellation.\n"
    "5. send_notification(channel: str, recipient: str, message: str) -> Notify the user via 'email', 'sms', or 'whatsapp'.\n\n"
    "Always include a notification step to confirm the final result to the user. "
    "Return ONLY valid JSON. Do not include markdown or extra text."
)


def _extract_tasks_from_text(text: str) -> list[dict[str, Any]]:
    """Parse and validate the JSON tasks structure returned by the model."""

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        # Try to recover if the model adds surrounding text.
        start = text.find("[")
        end = text.rfind("]")
        if start == -1 or end == -1 or end <= start:
            return []

        try:
            parsed = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return []

    if isinstance(parsed, dict) and "tasks" in parsed:
        parsed = parsed["tasks"]

    if not isinstance(parsed, list):
        return []

    valid_tasks: list[dict[str, Any]] = []
    for item in parsed:
        if not isinstance(item, dict):
            continue

        tool = item.get("tool")
        args = item.get("args")
        if isinstance(tool, str) and isinstance(args, dict):
            valid_tasks.append({"tool": tool, "args": args})

    return valid_tasks


async def plan_tasks(message: str) -> list[dict[str, Any]]:
    """Use Groq to convert natural language into a structured task list."""

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("[planner] GROQ_API_KEY is not set. Returning empty task list.")
        return []

    client = Groq(api_key=api_key)

    def _call_llm() -> str:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            temperature=0,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
        )
        content = completion.choices[0].message.content
        return content or "[]"

    try:
        raw_response = await asyncio.to_thread(_call_llm)
    except Exception as exc:
        # Treat API/network failures as no-plan results.
        print(f"[planner] Groq API call failed: {exc}")
        return []

    tasks = _extract_tasks_from_text(raw_response)

    # Debug logs for planner visibility during development.
    print(f"[planner] Raw Groq response: {raw_response}")
    print(f"[planner] Parsed tasks: {tasks}")

    return tasks
