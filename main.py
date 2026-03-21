from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

from dotenv import load_dotenv

from orchestrator import execute_tasks
from planner import plan_tasks


# Load environment variables from .env file.
load_dotenv()

# Create the FastAPI application instance.
app = FastAPI()


class AgentRequest(BaseModel):
    """Request schema for the /agent endpoint."""

    message: str


class AgentResponse(BaseModel):
    """Response schema for end-to-end agent execution results."""

    success: bool
    steps_executed: list[dict[str, Any]]
    final_status: str


@app.get("/")
def root() -> dict[str, str]:
    """Health/status endpoint to confirm the server is running."""

    return {"status": "running"}


@app.post("/agent", response_model=AgentResponse)
async def agent(payload: AgentRequest) -> AgentResponse:
    """Plan and execute tasks from the incoming natural-language message."""

    tasks = await plan_tasks(payload.message)
    result = await execute_tasks(tasks)
    return AgentResponse(**result)
