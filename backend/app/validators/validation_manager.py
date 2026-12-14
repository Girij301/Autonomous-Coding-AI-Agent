from app.core.config import settings
from app.core.logger import logger
from app.execution.context import ExecutionContext
from app.schemas.validation import ValidationResult
from app.services.docker_terminal_service import DockerTerminalService
from app.validators.base_validator import BaseValidator
from app.validators.terminal_validator import TerminalValidator


class ValidationManager:
    """
    Manages and executes all registered validators.
    """

    def __init__(
        self,
        validators: list[BaseValidator] | None = None,
        terminal_service: DockerTerminalService | None = None,
    ) -> None:

        self.terminal_service = terminal_service or DockerTerminalService()

        if validators is None:
            self.validators: list[BaseValidator] = []

            if settings.ENABLE_VALIDATION:
                self._register_default_validators()
        else:
            self.validators = validators

    def add_validator(
        self,
        validator: BaseValidator,
    ) -> None:
        self.validators.append(validator)

    def validate(
        self,
        context: ExecutionContext,
    ) -> list[ValidationResult]:
        results: list[ValidationResult] = []

        for validator in self.validators:
            validator_results = validator.validate(context)

            for result in validator_results:
                logger.info(
                    "Validation | " f"{result.validator} | " f"Success={result.success}"
                )

                results.append(result)

        return results

    def all_passed(
        self,
        context: ExecutionContext,
    ) -> tuple[bool, list[ValidationResult]]:
        results = self.validate(context)
        success = all(result.success for result in results)
        return success, results

    def has_validators(self) -> bool:
        return bool(self.validators)

    def clear(self) -> None:
        self.validators.clear()

    def _register_default_validators(self) -> None:
        for command, file_glob in settings.DEFAULT_VALIDATORS:
            self.add_validator(
                TerminalValidator(
                    command,
                    terminal_service=self.terminal_service,
                    file_glob=file_glob,
                )
            )
