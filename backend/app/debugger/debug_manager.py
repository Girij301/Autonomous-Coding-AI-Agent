from pathlib import Path

from app.core.logger import logger
from app.debugger.debug_agent import DebugAgent
from app.debugger.patch_applier import PatchApplier
from app.execution.failure_analyzer import FailureAnalyzer
from app.schemas.debug import DebugSuggestion
from app.schemas.execution import StepResult
from app.schemas.failure import FailureAnalysis
from app.schemas.planner import PlanStep
from app.schemas.validation import ValidationResult
from app.tools.file_tool import FileTool


class DebugManager:
    """
    Coordinates the complete debugging workflow.
    """

    def __init__(
        self,
        failure_analyzer: FailureAnalyzer | None = None,
        debug_agent: DebugAgent | None = None,
        patch_applier: PatchApplier | None = None,
    ) -> None:
        self.failure_analyzer = failure_analyzer or FailureAnalyzer()
        self.debug_agent = debug_agent or DebugAgent()
        self.patch_applier = patch_applier or PatchApplier()

    def _read_log_excerpt(
        self,
        cwd: str | None,
        workspace: Path,
        max_chars: int = 4000,
    ) -> str:
        """Read server.log from the failed step's working directory, if present."""
        log_path = (workspace / cwd / "server.log") if cwd else (workspace / "server.log")
        if log_path.exists():
            text = log_path.read_text(encoding="utf-8", errors="ignore")
            return text[-max_chars:]
        return ""

    def debug(
        self,
        result: StepResult | ValidationResult,
        history: list,
        workspace: Path,
        step: PlanStep | None = None,
        container=None,
    ) -> tuple[
        FailureAnalysis,
        DebugSuggestion,
        PlanStep | None,
    ]:
        """
        Analyze a failure, ask Gemini for a fix,
        and apply the generated patch.
        """

        analysis = self.failure_analyzer.analyze(result)

        logger.info(
            "Failure Analysis | "
            f"Category={analysis.category.value} | "
            f"Retryable={analysis.retryable} | "
            f"Reason={analysis.reason}"
        )

        if isinstance(result, StepResult):
            failure = result.output or {}
        else:
            failure = result.model_dump()

        if step is not None and step.action.value == "run_terminal":
            failure["failed_command"] = step.parameters.get("command")
            failure["cwd"] = step.parameters.get("cwd")

        file_tool = FileTool(workspace=workspace)

        workspace_snapshot: list[dict] = []

        def _walk(dir_path: Path):
            for entry in dir_path.iterdir():
                if entry.name in ("node_modules", ".git", "__pycache__", ".next"):
                    continue
                if entry.is_dir():
                    yield from _walk(entry)
                elif entry.is_file():
                    yield entry

        for path in _walk(workspace):
            relative_path = str(path.relative_to(workspace))
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
            except (UnicodeDecodeError, OSError):
                continue
            workspace_snapshot.append(
                {
                    "path": relative_path,
                    "content": content[:3000],
                }
            )

        cwd = step.parameters.get("cwd") if step is not None else None
        log_excerpt = self._read_log_excerpt(cwd=cwd, workspace=workspace)

        suggestion = self.debug_agent.analyze(
            failure=failure,
            history=history,
            workspace_snapshot=workspace_snapshot,
            log_excerpt=log_excerpt,
        )

        logger.info("Debug Suggestion | " f"Summary={suggestion.summary}")

        self.patch_applier.apply(
            suggestion=suggestion,
            workspace=workspace,
            cwd=cwd,
        )
        self.patch_applier.apply_dependency_patches(
            suggestion=suggestion,
            container=container,
        )

        if suggestion.files and cwd:
            self.patch_applier.restart_dev_server(
                cwd=cwd,
                container=container,
            )
        if (
            not suggestion.files
            and not suggestion.commands
            and not suggestion.dependencies
        ):
            logger.warning("Gemini returned no executable fix.")

        logger.info(
            "AI returned %d file patch(es), %d command patch(es), %d dependency patch(es)",
            len(suggestion.files),
            len(suggestion.commands),
            len(suggestion.dependencies),
        )

        for patch in suggestion.files:
            logger.info(
                "Patch: %s (%d chars)",
                patch.path,
                len(patch.content),
            )

        patched_step = step

        if step is not None:
            patched_step = self.patch_applier.apply_command_patches(
                suggestion=suggestion,
                step=step,
            )


        return analysis, suggestion, patched_step
