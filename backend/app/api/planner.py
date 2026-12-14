import json

from app.core.logger import logger
from app.dependencies import get_plan_repository
from app.repositories.plan_repository import PlanRepository
from app.schemas.base import APIResponse
from app.schemas.intent import IntentCheckRequest
from app.schemas.planner import (
    PlanRecordResponse,
    PlannerRequest,
    PlanUpdateRequest,
)
from app.services.intent_service import IntentService
from app.services.plan_memory import save_plan
from app.services.planner_service import PlannerService
from fastapi import APIRouter, Depends

router = APIRouter()

planner_service = PlannerService()

intent_service = IntentService()


def _to_record(plan_row) -> PlanRecordResponse:
    stored = json.loads(plan_row.plan)

    return PlanRecordResponse(
        plan_id=plan_row.id,
        session_id=plan_row.session_id,
        task=plan_row.user_task,
        plan=stored["plan"],
        status=plan_row.status,
        version=plan_row.version,
    )


@router.post("/planner/intent-check", response_model=APIResponse)
def check_intent(request: IntentCheckRequest):

    logger.info(f"Intent check request | Session={request.session_id}")

    result = intent_service.check(
        task=request.task,
        answers=request.answers,
    )

    logger.info(f"Intent check status: {result.status}")

    return APIResponse(
        message="Intent check completed.",
        data=result,
    )


@router.post("/planner", response_model=APIResponse)
def create_plan(request: PlannerRequest):

    logger.info(f"Planner request | Session={request.session_id}")

    plan = planner_service.create_plan(request.task)

    saved = save_plan(
        session_id=request.session_id,
        user_task=request.task,
        plan=plan.model_dump(),
    )

    logger.info("Planner request completed successfully.")

    record = PlanRecordResponse(
        plan_id=saved.id,
        session_id=saved.session_id,
        task=saved.user_task,
        plan=plan.plan,
        status=saved.status,
        version=saved.version,
    )

    return APIResponse(
        message="Execution plan generated successfully.",
        data=record,
    )


@router.get("/planner/by-session/{session_id}", response_model=APIResponse)
def get_plan_by_session(
    session_id: str,
    repository: PlanRepository = Depends(get_plan_repository),
):
    plan_row = repository.get_by_session(session_id)

    if plan_row is None:
        return APIResponse(
            message="No plan found for this session.",
            data=None,
        )

    return APIResponse(
        message="Plan fetched successfully.",
        data=_to_record(plan_row),
    )


@router.get("/planner/{plan_id}", response_model=APIResponse)
def get_plan(
    plan_id: int,
    repository: PlanRepository = Depends(get_plan_repository),
):
    plan_row = repository.get_by_id_or_404(plan_id)

    return APIResponse(
        message="Plan fetched successfully.",
        data=_to_record(plan_row),
    )


@router.patch("/planner/{plan_id}", response_model=APIResponse)
def update_plan(
    plan_id: int,
    request: PlanUpdateRequest,
    repository: PlanRepository = Depends(get_plan_repository),
):
    logger.info(f"Plan update request | Plan={plan_id}")

    steps = [step.model_dump() for step in request.plan]

    plan_row = repository.update_steps(plan_id, steps)

    logger.info(f"Plan {plan_id} updated to version {plan_row.version}.")

    return APIResponse(
        message="Plan updated successfully.",
        data=_to_record(plan_row),
    )


@router.post("/planner/{plan_id}/approve", response_model=APIResponse)
def approve_plan(
    plan_id: int,
    repository: PlanRepository = Depends(get_plan_repository),
):
    logger.info(f"Plan approval request | Plan={plan_id}")

    plan_row = repository.approve(plan_id)

    logger.info(f"Plan {plan_id} approved.")

    return APIResponse(
        message="Plan approved successfully.",
        data=_to_record(plan_row),
    )
