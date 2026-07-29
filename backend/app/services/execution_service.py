from pathlib import Path
from time import perf_counter
from uuid import uuid4

from app.execution.context import ExecutionContext
from app.execution.engine import ExecutionEngine
from app.monitoring.execution_metrics import execution_metrics
from app.repositories.debug_repository import DebugRepository
from app.repositories.execution_repository import ExecutionRepository
from app.repositories.execution_step_repository import ExecutionStepRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.retry_repository import RetryRepository
from app.repositories.validation_repository import ValidationRepository
from app.schemas.execution import ExecutionResult
from app.schemas.planner import PlanStep
from app.services.execution_persistence_service import ExecutionPersistenceService
from app.services.file_sync_service import FileSyncService
from sqlalchemy.orm import Session
from app.utils.path_utils import slugify_task

class ExecutionService:

    def __init__(
        self,
        db: Session,
        engine: ExecutionEngine | None = None,
    ) -> None:

        persistence_service = ExecutionPersistenceService(
            execution_repository=ExecutionRepository(db),
            execution_step_repository=ExecutionStepRepository(db),
            validation_repository=ValidationRepository(db),
            retry_repository=RetryRepository(db),
            debug_repository=DebugRepository(db),
        )

        plan_repository = PlanRepository(db)

        if engine is None:
            self.engine = ExecutionEngine(
                persistence_service=persistence_service,
                plan_repository=plan_repository,
            )
        else:
            self.engine = engine
            self.engine.persistence_service = persistence_service
            self.engine.plan_repository = plan_repository

    def execute_plan(
        self,
        *,
        plan: list[PlanStep],
        workspace: Path,
        session_id: str,
        plan_id: int,
        user_id: int,
        task: str,
    ) -> ExecutionResult:
        """
        Execute an entire plan.
        """

        slug = slugify_task(task)
        execution_workspace = workspace / f"{slug}_{uuid4().hex[:8]}"
        execution_workspace.mkdir(parents=True, exist_ok=True)

        context = ExecutionContext(
            workspace=execution_workspace,
            session_id=session_id,
            plan_id=plan_id,
            user_id=user_id,
            task=task,
        )

        execution_metrics.execution_started()

        start = perf_counter()

        try:
            result = self.engine.execute(
                plan=plan,
                context=context,
            )

            return result

        finally:
            duration = perf_counter() - start

            execution_metrics.execution_finished(
                success=locals().get("result", None) is not None and result.success,
                duration=duration,
            )
