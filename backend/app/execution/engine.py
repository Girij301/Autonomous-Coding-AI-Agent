from app.core.logger import logger
from app.debugger.debug_manager import DebugManager
from app.docker.docker_manager import DockerManager
from app.docker.execution_container import ExecutionContainer
from app.docker.sandbox import DEFAULT_SANDBOX
from app.execution.context import ExecutionContext
from app.execution.events.event_service import EventService
from app.execution.failure_analyzer import FailureAnalyzer
from app.execution.plan_sort import PlanDependencyError, topological_sort
from app.execution.retry_engine import RetryEngine
from app.execution.step_executor import StepExecutor
from app.execution.validation_engine import ValidationEngine
from app.repositories.plan_repository import PlanRepository
from app.schemas.execution import ExecutionResult, ExecutionStatus
from app.schemas.execution_memory import ExecutionMemory
from app.schemas.planner import PlanStep
from app.services.execution_persistence_service import ExecutionPersistenceService
from app.schemas.planner import ActionType
from app.services.file_sync_service import FileSyncService


class ExecutionEngine:
    """
    Coordinates execution of an entire plan.
    """

    def __init__(
        self,
        step_executor: StepExecutor | None = None,
        retry_engine: RetryEngine | None = None,
        failure_analyzer: FailureAnalyzer | None = None,
        debug_manager: DebugManager | None = None,
        validation_engine: ValidationEngine | None = None,
        persistence_service: ExecutionPersistenceService | None = None,
        event_service: EventService | None = None,
        plan_repository: PlanRepository | None = None,
    ) -> None:
        self.step_executor = step_executor or StepExecutor()
        self.retry_engine = retry_engine or RetryEngine()
        self.failure_analyzer = failure_analyzer or FailureAnalyzer()
        self.debug_manager = debug_manager or DebugManager()
        self.validation_engine = validation_engine or ValidationEngine()
        self.persistence_service = persistence_service
        self.events = event_service or EventService()
        self.plan_repository = plan_repository

    def _set_plan_status(self, context: ExecutionContext, status: str) -> None:
        if self.plan_repository is None or context.plan_id is None:
            return

        try:
            self.plan_repository.set_status(context.plan_id, status)
        except Exception:
            logger.exception(
                "Failed to update plan status | plan_id=%s status=%s",
                context.plan_id,
                status,
            )

    def _build_result(
        self,
        *,
        success: bool,
        memory: ExecutionMemory,
        context: ExecutionContext,
    ) -> ExecutionResult:
        execution_summary = None

        if self.persistence_service is not None and context.execution is not None:
            execution_summary = self.persistence_service.build_execution_summary(
                execution=context.execution,
                workspace=str(context.workspace),
            )

        return ExecutionResult(
            success=success,
            steps=memory.step_results,
            execution=execution_summary,
        )

    def _sync_files(self, context: ExecutionContext) -> None:
        """
        Upload generated files to storage before reporting
        the execution as finished, so downloads are available
        immediately when the frontend is notified.
        """
        if self.persistence_service is None or context.execution is None:
            return

        try:
            sync_db = self.persistence_service.execution_repository.db
            FileSyncService(sync_db).sync_execution_files(
                user_id=context.user_id,
                execution_id=context.execution.id,
                workspace=context.workspace,
            )
        except Exception:
            logger.exception(
                "File sync to storage failed | execution_id=%s",
                context.execution.id,
            )

    def execute(
        self,
        plan: list[PlanStep],
        context: ExecutionContext,
    ) -> ExecutionResult:
        """
        Execute all plan steps sequentially with
        automatic retries and AI-powered debugging.
        """

        memory = ExecutionMemory()

        finished_event_sent = False
        ai_debugging = False

        try:
            plan = topological_sort(plan)
        except PlanDependencyError as exc:
            logger.error("Invalid plan dependency graph: %s", exc)

            self._set_plan_status(context, "failed")

            return ExecutionResult(
                success=False,
                steps=[],
                execution=None,
            )

        context.planned_files = [
            step.parameters["relative_path"]
            for step in plan
            if step.action
            in (
                ActionType.CREATE_FILE,
                ActionType.WRITE_FILE,
                ActionType.APPEND_FILE,
            )
            and "relative_path" in step.parameters
        ]

        docker_manager = DockerManager()

        container = ExecutionContainer(
            docker_manager,
            DEFAULT_SANDBOX.to_container_config(
                workspace_host=docker_manager.resolve_host_workspace(
                    context.workspace,
                ),
            ),
        )

        container.create()
        container.start()
        context.container = container

        try:

            if self.persistence_service is not None:
                context.execution = self.persistence_service.create_execution(
                    session_id=context.session_id,
                    plan_id=context.plan_id,
                    total_steps=len(plan),
                    user_id=context.user_id,
                    task=context.task,
                    workspace_path=context.workspace.name,
                )

            self._set_plan_status(context, "executing")

            self.events.execution_started(
                context=context,
                total_steps=len(plan),
            )

            needs_browser = any(
                step.action
                in (
                    ActionType.BROWSE_PAGE,
                    ActionType.BROWSER_CLICK,
                    ActionType.BROWSER_FILL,
                )
                for step in plan
            )

            if needs_browser:
                check_result = container.execute(
                    "python -c \"import playwright; print('ok')\"",
                    cwd=None,
                    timeout=15,
                )

                if check_result.exit_code != 0:
                    logger.info(
                        "Playwright not found in sandbox image — installing "
                        "(this image should be rebuilt with Playwright baked in)."
                    )

                    install_result = container.execute(
                        "pip install playwright && playwright install --with-deps chromium",
                        cwd=None,
                        timeout=220,
                    )

                    if install_result.exit_code != 0:
                        logger.error(
                            "Failed to install Playwright in sandbox: %s",
                            install_result.stderr,
                        )

                        if (
                            self.persistence_service is not None
                            and context.execution is not None
                        ):
                            self.persistence_service.complete_execution(
                                execution=context.execution,
                                success=False,
                            )

                        self._set_plan_status(context, "failed")
                        self._sync_files(context)

                        self.events.execution_finished(
                            context=context,
                            success=False,
                            execution=None,
                        )

                        return self._build_result(
                            success=False,
                            memory=memory,
                            context=context,
                        )

                    logger.info("Playwright installed successfully.")
                else:
                    logger.info("Playwright already present in sandbox image.")

            last_server_start_command: str | None = None
            last_server_start_cwd: str | None = None

            for step in plan:

                memory.reset_retry()
                memory.reset_ai_fix_attempts()

                ai_debugging = False

                while True:

                    self.events.step_started(
                        context=context,
                        step=step,
                    )

                    result = self.step_executor.execute(
                        step=step,
                        context=context,
                    )

                    memory.add_result(result)

                    if (
                        self.persistence_service is not None
                        and context.execution is not None
                    ):
                        self.persistence_service.record_step(
                            execution=context.execution,
                            step=step,
                            result=result,
                        )

                    self.events.step_completed(
                        context=context,
                        step=step,
                        result=result,
                    )

                    if result.status == ExecutionStatus.SUCCESS:
                        if (
                            step.action == ActionType.RUN_TERMINAL
                            and "&" in step.parameters.get("command", "")
                            and "server.log" in step.parameters.get("command", "")
                        ):
                            last_server_start_command = step.parameters["command"]
                            last_server_start_cwd = step.parameters.get("cwd")
                        break

                    analysis = self.failure_analyzer.analyze(result)

                    logger.info(
                        "Failure Analysis | "
                        f"Category={analysis.category.value} | "
                        f"Retryable={analysis.retryable} | "
                        f"Reason={analysis.reason}"
                    )

                    memory.increment_retry()

                    should_retry = self.retry_engine.should_retry(
                        analysis,
                        memory.retry_count,
                    )

                    if should_retry:

                        if (
                            self.persistence_service is not None
                            and context.execution is not None
                        ):
                            self.persistence_service.record_retry(
                                execution=context.execution,
                                step=step,
                                retry_attempt=memory.retry_count,
                                analysis=analysis,
                                previous_error=(
                                    result.output.get("error")
                                    if isinstance(result.output, dict)
                                    else None
                                ),
                                success=False,
                            )

                        logger.info(
                            f"Retrying step {step.step} "
                            f"(attempt "
                            f"{memory.retry_count}/"
                            f"{self.retry_engine.max_retries})"
                        )

                        self.events.retry_started(
                            context=context,
                            step=step,
                            retry_count=memory.retry_count,
                            reason=analysis.reason,
                        )

                        self.events.retry_completed(
                            context=context,
                            step=step,
                            retry_count=memory.retry_count,
                            success=False,
                        )

                        continue

                    logger.error(
                        f"Step {step.step} failed after "
                        f"{memory.retry_count} retries."
                    )

                    # ---------------------------------------------------------
                    # RETRY EXHAUSTED / NON-RETRYABLE FAILURE
                    # ---------------------------------------------------------

                    if not analysis.retryable:

                        logger.warning(
                            "Non-retryable failure detected. "
                            "Skipping automatic retries and requesting AI debugging."
                        )

                    # ---------------------------------------------------------
                    # AI DEBUGGING
                    # ---------------------------------------------------------

                    memory.increment_ai_fix_attempt()

                    if memory.ai_fix_attempts > self.retry_engine.max_ai_fix_attempts:

                        logger.error("Maximum AI fix attempts reached.")

                        if (
                            self.persistence_service is not None
                            and context.execution is not None
                        ):
                            self.persistence_service.complete_execution(
                                execution=context.execution,
                                success=False,
                            )

                        self._set_plan_status(context, "failed")

                        summary = self._build_result(
                            success=False,
                            memory=memory,
                            context=context,
                        ).execution

                        self._sync_files(context)

                        self.events.execution_finished(
                            context=context,
                            success=False,
                            execution=summary,
                        )

                        finished_event_sent = True

                        return self._build_result(
                            success=False,
                            memory=memory,
                            context=context,
                        )

                    logger.info("Requesting AI debugging...")

                    self.events.debug_started(
                        context=context,
                        step=step,
                        attempt=memory.ai_fix_attempts,
                    )

                    analysis, suggestion, patched_step = self.debug_manager.debug(
                        result=result,
                        history=[
                            step_result.model_dump()
                            for step_result in memory.step_results
                        ],
                        workspace=context.workspace,
                        step=step,
                        container=context.container,
                    )

                    if patched_step is not None:
                        step = patched_step

                    if (
                        self.persistence_service is not None
                        and context.execution is not None
                    ):
                        self.persistence_service.record_debug(
                            execution=context.execution,
                            step=step,
                            attempt_number=memory.ai_fix_attempts,
                            failure_summary=analysis.reason,
                            ai_summary=suggestion.summary,
                            success=True,
                        )

                    self.events.debug_completed(
                        context=context,
                        step=step,
                        attempt=memory.ai_fix_attempts,
                        success=True,
                    )

                    if last_server_start_command is not None:
                        logger.info(
                            "Restarting dev server after AI patch to pick up "
                            "file changes (process may be stuck in a crash loop)."
                        )
                        try:
                            context.container.execute(
                                "pkill -f 'next dev' ; pkill -f 'npm run dev' ; "
                                "pkill -f 'vite' ; pkill -f 'python -m http.server' ; "
                                "true",
                                cwd=None,
                                timeout=15,
                            )
                            import time as _time

                            _time.sleep(2)
                            context.container.execute(
                                last_server_start_command,
                                cwd=last_server_start_cwd,
                                timeout=15,
                            )
                        except Exception:
                            logger.exception(
                                "Failed to restart dev server after AI patch; "
                                "proceeding to retry anyway."
                            )

                    logger.info("Retrying step after AI patch...")

                    memory.reset_retry()
                    #ai_debugging = True

            self.events.validation_started(
                context=context,
            )

            validation = self.validation_engine.validate(
                context=context,
                history=[
                    step_result.model_dump() for step_result in memory.step_results
                ],
            )

            if self.persistence_service is not None and context.execution is not None:
                for validation_result in validation.results:
                    self.persistence_service.record_validation(
                        execution=context.execution,
                        validation_result=validation_result,
                    )

            self.events.validation_completed(
                context=context,
                success=validation.success,
                results=validation.results,
            )

            if not validation.success:

                logger.error("Workspace validation failed.")

                if (
                    self.persistence_service is not None
                    and context.execution is not None
                ):
                    self.persistence_service.complete_execution(
                        execution=context.execution,
                        success=False,
                    )

                self._set_plan_status(context, "failed")

                summary = self._build_result(
                    success=False,
                    memory=memory,
                    context=context,
                ).execution

                self._sync_files(context)

                self.events.execution_finished(
                    context=context,
                    success=False,
                    execution=summary,
                )
                finished_event_sent = True

                return self._build_result(
                    success=False,
                    memory=memory,
                    context=context,
                )

            logger.info("Workspace validation passed.")

            if self.persistence_service is not None and context.execution is not None:
                self.persistence_service.complete_execution(
                    execution=context.execution,
                    success=True,
                )

            self._set_plan_status(context, "completed")

            summary = self._build_result(
                success=True,
                memory=memory,
                context=context,
            ).execution

            self._sync_files(context)

            self.events.execution_finished(
                context=context,
                success=True,
                execution=summary,
            )

            finished_event_sent = True
            return self._build_result(
                success=True,
                memory=memory,
                context=context,
            )

        except Exception:

            if not finished_event_sent:
                summary = None

                if (
                    self.persistence_service is not None
                    and context.execution is not None
                ):
                    try:
                        self.persistence_service.complete_execution(
                            execution=context.execution,
                            success=False,
                        )
                    except Exception:
                        logger.exception(
                            "Failed to persist execution failure; "
                            "rolling back session and continuing cleanup."
                        )
                        try:
                            self.persistence_service.execution_repository.db.rollback()
                        except Exception:
                            pass

                    summary = self._build_result(
                        success=False,
                        memory=memory,
                        context=context,
                    ).execution

                self._set_plan_status(context, "failed")

                self._sync_files(context)

                self.events.execution_finished(
                    context=context,
                    success=False,
                    execution=summary,
                )

            raise

        finally:
            if context.container is not None:
                context.container.close()
                context.container = None
