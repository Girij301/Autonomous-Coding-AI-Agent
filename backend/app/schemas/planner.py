from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ActionType(str, Enum):
    CREATE_DIRECTORY = "create_directory"
    CREATE_FILE = "create_file"
    WRITE_FILE = "write_file"
    APPEND_FILE = "append_file"
    DELETE_FILE = "delete_file"
    READ_FILE = "read_file"
    LIST_DIRECTORY = "list_directory"
    RUN_TERMINAL = "run_terminal"
    BROWSE_PAGE = "browse_page"
    BROWSER_CLICK = "browser_click"
    BROWSER_FILL = "browser_fill"
    BROWSER_CHECK_STATUS = "browser_check_status"


class PlannerRequest(BaseModel):
    session_id: str = Field(...)

    task: str = Field(...)


class PlanStep(BaseModel):
    step: int

    action: ActionType

    description: str

    goal: str | None = None

    depends_on: list[int] = Field(default_factory=list)

    parameters: dict[str, Any] = Field(default_factory=dict)


class PlannerResponse(BaseModel):
    task: str

    plan: list[PlanStep]


class PlanRecordResponse(BaseModel):
    plan_id: int

    session_id: str

    task: str

    plan: list[PlanStep]

    status: str

    version: int


class PlanUpdateRequest(BaseModel):
    plan: list[PlanStep]
