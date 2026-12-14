from pydantic import BaseModel, Field


class ExecuteRequest(BaseModel):
    """
    Request to execute an approved plan.
    """

    session_id: str = Field(
        ...,
        min_length=1,
    )

    plan_id: int = Field(...)
