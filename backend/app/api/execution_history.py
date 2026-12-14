from app.auth.dependencies import get_current_user
from app.dependencies import get_execution_history_service
from app.models.user import User
from app.schemas.execution_history import (
    DebugRecordResponse,
    ExecutionHistoryResponse,
    ExecutionStepResponse,
    RetryRecordResponse,
    ValidationRecordResponse,
)
from app.services.execution_history_service import ExecutionHistoryService
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter()


@router.get(
    "/executions",
    response_model=list[ExecutionHistoryResponse],
    tags=["Execution History"],
)
def list_executions(
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(
        get_execution_history_service,
    ),
):
    """
    Return all executions belonging to the current user.
    """
    return history_service.list_executions(user_id=current_user.id)


@router.get(
    "/executions/{execution_id}",
    response_model=ExecutionHistoryResponse,
    tags=["Execution History"],
)
def get_execution(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(
        get_execution_history_service,
    ),
):
    """
    Return a single execution, if owned by the current user.
    """

    execution = history_service.get_execution(execution_id, user_id=current_user.id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    return execution


@router.get(
    "/executions/{execution_id}/steps",
    response_model=list[ExecutionStepResponse],
    tags=["Execution History"],
)
def get_execution_steps(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(
        get_execution_history_service,
    ),
):
    """
    Return execution steps.
    """

    execution = history_service.get_execution(execution_id, user_id=current_user.id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    return history_service.get_execution_steps(execution_id)


@router.get(
    "/executions/{execution_id}/validations",
    response_model=list[ValidationRecordResponse],
    tags=["Execution History"],
)
def get_validation_records(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(
        get_execution_history_service,
    ),
):
    """
    Return validation records.
    """

    execution = history_service.get_execution(execution_id, user_id=current_user.id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    return history_service.get_validation_records(execution_id)


@router.get(
    "/executions/{execution_id}/retries",
    response_model=list[RetryRecordResponse],
    tags=["Execution History"],
)
def get_retry_records(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(
        get_execution_history_service,
    ),
):
    """
    Return retry records.
    """

    execution = history_service.get_execution(execution_id, user_id=current_user.id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    return history_service.get_retry_records(execution_id)


@router.get(
    "/executions/{execution_id}/debug",
    response_model=list[DebugRecordResponse],
    tags=["Execution History"],
)
def get_debug_records(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(
        get_execution_history_service,
    ),
):
    """
    Return debug records.
    """

    execution = history_service.get_execution(execution_id, user_id=current_user.id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    return history_service.get_debug_records(execution_id)


@router.get(
    "/executions/by-session/{session_id}",
    response_model=ExecutionHistoryResponse,
    tags=["Execution History"],
)
def get_execution_by_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    history_service: ExecutionHistoryService = Depends(get_execution_history_service),
):
    execution = history_service.get_execution_by_session(
        session_id, user_id=current_user.id
    )

    if execution is None:
        raise HTTPException(status_code=404, detail="Execution not found.")

    return execution
