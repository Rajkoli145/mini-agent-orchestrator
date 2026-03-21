from typing import Any, Awaitable, Callable

from planner import plan_tasks
from tools import (
    book_service,
    cancel_booking,
    check_availability,
    process_refund,
    send_notification,
)

ToolFunc = Callable[..., Awaitable[dict[str, object]]]


TOOL_REGISTRY: dict[str, ToolFunc] = {
    "check_availability": check_availability,
    "book_service": book_service,
    "cancel_booking": cancel_booking,
    "process_refund": process_refund,
    "send_notification": send_notification,
}


def _build_failure_response(
    steps_executed: list[dict[str, Any]], final_status: str
) -> dict[str, Any]:
    """Build a consistent failure response payload."""

    return {
        "success": False,
        "steps_executed": steps_executed,
        "final_status": final_status,
    }


async def execute_tasks(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Execute planned tasks sequentially and stop at the first failure."""

    steps_executed: list[dict[str, Any]] = []

    for task in tasks:
        tool_name = task.get("tool")
        args = task.get("args")

        if not isinstance(tool_name, str) or not isinstance(args, dict):
            step_result = {
                "task": task,
                "result": {
                    "success": False,
                    "message": "Invalid task format. Expected {'tool': str, 'args': dict}.",
                },
            }
            steps_executed.append(step_result)
            return _build_failure_response(
                steps_executed, "Stopped: invalid task format."
            )

        tool = TOOL_REGISTRY.get(tool_name)
        if tool is None:
            step_result = {
                "task": task,
                "result": {
                    "success": False,
                    "message": f"Unknown tool '{tool_name}'.",
                },
            }
            steps_executed.append(step_result)
            return _build_failure_response(steps_executed, "Stopped: unknown tool requested.")

        try:
            result = await tool(**args)
        except TypeError as exc:
            step_result = {
                "task": task,
                "result": {
                    "success": False,
                    "message": f"Invalid arguments for tool '{tool_name}': {exc}",
                },
            }
            steps_executed.append(step_result)
            return _build_failure_response(steps_executed, "Stopped: invalid tool arguments.")
        except Exception as exc:
            step_result = {
                "task": task,
                "result": {
                    "success": False,
                    "message": f"Tool '{tool_name}' execution error: {exc}",
                },
            }
            steps_executed.append(step_result)
            return _build_failure_response(steps_executed, "Stopped: tool execution error.")

        step_result = {
            "task": task,
            "result": result,
        }
        steps_executed.append(step_result)

        if not bool(result.get("success")):
            return _build_failure_response(
                steps_executed,
                f"Stopped: tool '{tool_name}' reported failure.",
            )

    return {
        "success": True,
        "steps_executed": steps_executed,
        "final_status": "All tasks completed successfully.",
    }


async def orchestrate_message(message: str) -> dict[str, Any]:
    """Plan tasks from natural language and execute them in order."""

    tasks = await plan_tasks(message)
    return await execute_tasks(tasks)
