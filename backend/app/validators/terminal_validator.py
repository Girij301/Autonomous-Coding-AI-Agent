from app.execution.context import ExecutionContext
from app.schemas.validation import ValidationResult
from app.services.docker_terminal_service import DockerTerminalService
from app.validators.base_validator import BaseValidator


class TerminalValidator(BaseValidator):
    """
    Executes a terminal command to validate the workspace.

    Runs inside the execution's Docker sandbox (context.container)
    when available, matching how run_terminal plan-steps execute,
    so validation is correctly scoped to the current workspace and
    does not depend on tools being installed on the backend host.
    """

    def __init__(
        self,
        command: str,
        terminal_service: DockerTerminalService | None = None,
        file_glob: str | None = None,
    ) -> None:
        self.command = command
        self.terminal_service = terminal_service or DockerTerminalService()
        self.file_glob = file_glob

    def _has_matching_files(self, context: ExecutionContext) -> bool:
        if self.file_glob is None:
            return True

        excluded_dirs = {"node_modules", ".git", "__pycache__", ".next", "dist", "build"}

        for path in context.workspace.rglob(self.file_glob):
            if not any(part in excluded_dirs for part in path.parts):
                return True

        return False

    @staticmethod
    def _normalize_result(result) -> dict:
        """
        DockerTerminalService.execute_command() returns either:
        - an ExecResult-like object (attributes: exit_code, stdout, stderr, execution_time)
          when running inside context.container, or
        - a plain dict (from TerminalTool/LocalExecutor) when running locally.
        Normalize both into one dict shape.
        """
        if isinstance(result, dict):
            return result

        exit_code = getattr(result, "exit_code", None)

        return {
            "success": getattr(result, "success", exit_code == 0),
            "stdout": getattr(result, "stdout", ""),
            "stderr": getattr(result, "stderr", ""),
            "exit_code": exit_code,
            "execution_time": getattr(result, "execution_time", None),
        }

    def validate(
        self,
        context: ExecutionContext,
    ) -> ValidationResult:
        """
        Execute the validation command, unless skipped due to
        no relevant files being present.
        """

        if not self._has_matching_files(context):
            return ValidationResult(
                success=True,
                validator=self.command,
                output={"skipped": True, "reason": f"No files matching '{self.file_glob}'"},
                message="Validation skipped (no relevant files).",
            )

        raw_result = self.terminal_service.execute_command(
            context=context,
            command=self.command,
            cwd=".",
        )

        result = self._normalize_result(raw_result)

        return ValidationResult(
            success=result["success"],
            validator=self.command,
            output=result,
            message=(
                "Validation passed." if result["success"] else "Validation failed."
            ),
        )