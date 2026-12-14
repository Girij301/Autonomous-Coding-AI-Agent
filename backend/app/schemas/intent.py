from typing import Literal

from pydantic import BaseModel, Field


class ClarificationQuestion(BaseModel):
    id: str

    question: str

    options: list[str] | None = None


class IntentCheckRequest(BaseModel):
    session_id: str = Field(..., min_length=1)

    task: str = Field(..., min_length=1, max_length=2000)

    answers: dict[str, str] | None = None


class IntentCheckResponse(BaseModel):
    status: Literal["sufficient", "needs_clarification"]

    questions: list[ClarificationQuestion] = Field(default_factory=list)

    enriched_task: str | None = None
