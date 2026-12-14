from app.execution.context import ExecutionContext
from app.tools.terminal_tool import TerminalTool

SLOW_COMMAND_PATTERNS = (
    "npm install",
    "npm ci",
    "npm run build",
    "yarn install",
    "yarn build",
    "pip install",
    "apt-get install",
    "pnpm install",
    "playwright install",
)


class DockerTerminalService:
    """
    Executes terminal commands.

    If a Docker container exists in the execution context,
    commands are executed inside Docker.

    Otherwise, commands are executed locally. This preserves
    compatibility with the existing execution engine and tests.
    """

    def __init__(self) -> None:
        self.local_terminal = TerminalTool()

    def _resolve_timeout(self, command: str, timeout: int | None) -> int:
        if timeout is not None:
            return timeout
        if any(pattern in command for pattern in SLOW_COMMAND_PATTERNS):
            return 300
        return 60

    def execute_command(
        self,
        context: ExecutionContext,
        command: str,
        cwd: str | None = None,
        timeout: int | None = None,
    ):
        """
        Execute a shell command using the appropriate backend.
        """

        resolved_timeout = self._resolve_timeout(command, timeout)

        # Docker execution
        if context.container is not None:
            return context.container.execute(
                command=command,
                cwd=cwd,
                timeout=resolved_timeout,
            )

        # Local execution
        return self.local_terminal.run(
            command=command,
            cwd=cwd,
            timeout=resolved_timeout,
        )
