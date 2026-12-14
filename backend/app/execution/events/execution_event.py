from datetime import datetime, timezone
from typing import Any

from app.execution.events.event_types import ExecutionEventType
from pydantic import BaseModel, Field


class ExecutionEvent(BaseModel):
    """
    Represents a single execution event.
    """

    type: ExecutionEventType
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    session_id: str | None = None
    execution_id: int | None = None
    step_number: int | None = None
    message: str
    payload: dict[str, Any] | None = None
