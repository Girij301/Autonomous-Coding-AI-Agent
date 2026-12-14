from app.execution.context import ExecutionContext
from app.execution.handlers.write_file_handler import WriteFileHandler
from app.schemas.planner import ActionType, PlanStep
from app.services.docker_terminal_service import DockerTerminalService
from app.tools.file_tool import FileTool
from app.tools.browser_tool import BrowserTool

UI_EXTENSIONS = {".html", ".css", ".jsx", ".tsx", ".vue", ".svelte", ".scss"}


class ToolRegistry:
    """
    Maps plan actions to executable tool handlers.
    """

    def __init__(
        self,
        context: ExecutionContext,
        terminal_service: DockerTerminalService | None = None,
    ) -> None:

        self.context = context

        self.file_tool = FileTool(
            workspace=context.workspace,
        )

        self.write_file_handler = WriteFileHandler(self.file_tool)
        self.terminal_service = terminal_service or DockerTerminalService()  # moved up
        self.browser_tool = BrowserTool(self.terminal_service)

    def get_handler(
        self,
        step: PlanStep,
    ):
        handlers = {
            ActionType.CREATE_DIRECTORY: (
                lambda: self.file_tool.create_directory(**step.parameters)
            ),
            ActionType.CREATE_FILE: (
                lambda: self.file_tool.create_file(**step.parameters)
            ),
            ActionType.WRITE_FILE: (
                lambda: self.write_file_handler.execute(
                    relative_path=step.parameters["relative_path"],
                    content=step.parameters.get("content"),
                    goal=step.parameters.get("goal"),
                    step_description=step.description,
                    project_files=self._list_all_project_files(),
                    related_files_content=self._get_related_files_content(
                        step.parameters["relative_path"]
                    ),
                )
            ),
            ActionType.APPEND_FILE: (
                lambda: self.file_tool.append_file(
                    relative_path=step.parameters["relative_path"],
                    content=step.parameters.get(
                        "content",
                        step.parameters.get("goal", ""),
                    ),
                )
            ),
            ActionType.READ_FILE: (lambda: self.file_tool.read_file(**step.parameters)),
            ActionType.DELETE_FILE: (
                lambda: self.file_tool.delete_file(**step.parameters)
            ),
            ActionType.LIST_DIRECTORY: (
                lambda: self.file_tool.list_directory(**step.parameters)
            ),
            ActionType.RUN_TERMINAL: (
                lambda: self.terminal_service.execute_command(
                    context=self.context,
                    **step.parameters,
                )
            ),
            ActionType.BROWSE_PAGE: (
                lambda: self.browser_tool.browse(
                    context=self.context,
                    url=step.parameters["url"],
                    action=step.parameters.get("action", "screenshot"),
                    selector=step.parameters.get("selector"),
                )
            ),
            ActionType.BROWSER_CLICK: (
                lambda: self.browser_tool.click(
                    context=self.context,
                    url=step.parameters["url"],
                    selector=step.parameters["selector"],
                )
            ),
            ActionType.BROWSER_FILL: (
                lambda: self.browser_tool.fill_form(
                    context=self.context,
                    url=step.parameters["url"],
                    fields=step.parameters["fields"],
                    submit_selector=step.parameters.get("submit_selector"),
                )
            ),
            ActionType.BROWSER_CHECK_STATUS: (
                lambda: self.browser_tool.check_status(
                    context=self.context,
                    url=step.parameters["url"],
                    max_attempts=step.parameters.get("max_attempts", 5),
                    delay=step.parameters.get("delay", 1),
                )
            ),
        }

        return handlers.get(step.action)

    def _list_all_project_files(self) -> list[str]:
        return list(self.context.planned_files or [])

    def _get_related_files_content(
        self,
        relative_path: str,
    ) -> dict[str, str]:
        """
        Pull in content of key sibling files (package.json in the
        same directory, index.html if generating JS/CSS, and
        DESIGN.md if generating any UI file) so the model stays
        consistent with existing names/exports/IDs and design intent.
        """
        from pathlib import Path

        related: dict[str, str] = {}
        target_dir = Path(relative_path).parent

        candidates = [
            target_dir / "package.json",
            target_dir / "index.html",
        ]

        is_ui_file = any(relative_path.endswith(ext) for ext in UI_EXTENSIONS)

        if is_ui_file:
            # DESIGN.md may live in the target dir or any parent up to
            # the project root, so walk upward until we find it.
            search_dir = target_dir
            while True:
                candidates.append(search_dir / "DESIGN.md")
                if search_dir == search_dir.parent or str(search_dir) in ("", "."):
                    break
                search_dir = search_dir.parent

        for candidate in candidates:
            candidate_str = str(candidate)
            if candidate_str == relative_path:
                continue
            if self.file_tool.exists(candidate_str):
                try:
                    related[candidate_str] = self.file_tool.read_file(candidate_str)
                except Exception:
                    pass

        return related
