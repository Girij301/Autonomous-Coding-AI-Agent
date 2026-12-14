import json

from app.core.config import settings
from app.repositories.plan_repository import PlanRepository
from app.schemas.execute import ExecuteRequest
from app.schemas.execution import ExecutionResult
from app.schemas.planner import PlanStep
from app.services.execution_service import ExecutionService
from fastapi import HTTPException
from sqlalchemy.orm import Session


class AgentService:

    def __init__(
        self,
        db: Session,
        plan_repository: PlanRepository | None = None,
        execution_service: ExecutionService | None = None,
    ) -> None:

        self.plan_repository = plan_repository or PlanRepository(db)

        self.execution_service = execution_service or ExecutionService(db=db)

    def execute(
        self,
        request: ExecuteRequest,
        user_id: int,
    ) -> ExecutionResult:

        plan_row = self.plan_repository.get_by_id_or_404(request.plan_id)

        if plan_row.status != "approved":
            raise HTTPException(
                status_code=400,
                detail=f"Plan {request.plan_id} is '{plan_row.status}'. "
                "Only approved plans can be executed.",
            )

        stored = json.loads(plan_row.plan)
        steps = [PlanStep(**step) for step in stored["plan"]]

        return self.execution_service.execute_plan(
            plan=steps,
            workspace=settings.WORKSPACE_DIR,
            session_id=request.session_id,
            plan_id=plan_row.id,
            user_id=user_id,
            task=plan_row.user_task,
        )
