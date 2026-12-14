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

    def _find_matching_dirs(self, context: ExecutionContext) -> list[str]:
        """
        Returns all relative directories (as strings, "." for workspace root)
        containing a file matching file_glob, deduplicated. If file_glob is
        None, validation always runs once at the workspace root.
        """
        if self.file_glob is None:
            return ["."]

        excluded_dirs = {
            "node_modules",
            ".git",
            "__pycache__",
            ".next",
            "dist",
            "build",
        }

        matched_dirs: list[str] = []

        for path in context.workspace.rglob(self.file_glob):
            if any(part in excluded_dirs for part in path.parts):
                continue

            relative_dir = path.parent.relative_to(context.workspace)
            relative_dir_str = str(relative_dir) if str(relative_dir) != "." else "."

            if relative_dir_str not in matched_dirs:
                matched_dirs.append(relative_dir_str)

        return matched_dirs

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
    ) -> list[ValidationResult]:
        """
        Execute the validation command in every directory containing the
        matched file_glob. Returns one ValidationResult per directory.
        If no directories match, returns a single skipped result.
        """

        matched_dirs = self._find_matching_dirs(context)

        if not matched_dirs:
            return [
                ValidationResult(
                    success=True,
                    validator=self.command,
                    output={
                        "skipped": True,
                        "reason": f"No files matching '{self.file_glob}'",
                    },
                    message="Validation skipped (no relevant files).",
                )
            ]

        results: list[ValidationResult] = []

        for directory in matched_dirs:
            raw_result = self.terminal_service.execute_command(
                context=context,
                command=self.command,
                cwd=directory,
            )

            result = self._normalize_result(raw_result)

            label = (
                self.command if directory == "." else f"{self.command} ({directory})"
            )

            results.append(
                ValidationResult(
                    success=result["success"],
                    validator=label,
                    output=result,
                    message=(
                        "Validation passed."
                        if result["success"]
                        else "Validation failed."
                    ),
                )
            )

        return results
