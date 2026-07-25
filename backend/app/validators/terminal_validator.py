from app.execution.context import ExecutionContext
from app.schemas.validation import ValidationResult
from app.tools.terminal_tool import TerminalTool
from app.validators.base_validator import BaseValidator


class TerminalValidator(BaseValidator):
    """
    Executes a terminal command to validate the workspace.
    """

    def __init__(
        self,
        command: str,
        terminal_tool: TerminalTool | None = None,
        file_glob: str | None = None,
    ) -> None:
        """
        Args:
            command: Shell command to run for validation.
            terminal_tool: Optional terminal tool override.
            file_glob: If provided, this validator only runs when at
                       least one file matching this glob pattern
                       exists in the workspace (e.g. "*.py"). If no
                       matching files exist, validation is skipped
                       and treated as a pass.
        """
        self.command = command
        self.terminal_tool = terminal_tool or TerminalTool()
        self.file_glob = file_glob

    def _has_matching_files(self, context: ExecutionContext) -> bool:
        if self.file_glob is None:
            return True

        return any(context.workspace.rglob(self.file_glob))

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

        result = self.terminal_tool.run(
            command=self.command,
            cwd=".",
        )

        return ValidationResult(
            success=result["success"],
            validator=self.command,
            output=result,
            message=(
                "Validation passed." if result["success"] else "Validation failed."
            ),
        )