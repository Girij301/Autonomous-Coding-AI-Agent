from pathlib import Path

from app.core.logger import logger
from app.schemas.debug import DebugSuggestion
from app.schemas.planner import PlanStep
from app.tools.file_tool import FileTool


class PatchApplier:
    """
    Applies AI-generated patches to the workspace
    and execution plan.
    """

    def apply(
        self,
        suggestion: DebugSuggestion,
        workspace: Path,
        cwd: str | None = None,
    ) -> None:
        """
        Apply all file modifications.
        """

        file_tool = FileTool(
            workspace=workspace,
        )

        for patch in suggestion.files:

            relative_path = patch.path

            if not file_tool.exists(relative_path) and cwd:
                candidate = f"{cwd.rstrip('/')}/{relative_path.lstrip('/')}"
                if file_tool.exists(candidate):
                    relative_path = candidate

            if file_tool.exists(relative_path):
                file_tool.write_file(
                    relative_path=relative_path,
                    content=patch.content,
                )
                logger.info("Updated %s", relative_path)

            else:
                if cwd and not relative_path.startswith(cwd):
                    relative_path = f"{cwd.rstrip('/')}/{relative_path.lstrip('/')}"

                file_tool.create_file(
                    relative_path=relative_path,
                    content=patch.content,
                )
                logger.info("Created %s", relative_path)

    def apply_command_patches(
        self,
        suggestion: DebugSuggestion,
        step: PlanStep,
    ) -> PlanStep:
        """
        Apply AI-generated command replacements
        to the current plan step.
        """

        updated_parameters = dict(step.parameters)

        # Patch terminal commands
        command = updated_parameters.get("command")

        if command:
            matched = False
            for patch in suggestion.commands:
                old = (patch.old or "").strip()
                if not old:
                    continue
                if old == command:
                    updated_parameters["command"] = patch.new
                    logger.info(
                        "Command patch applied (exact match): %s -> %s",
                        old, patch.new,
                    )
                    matched = True
                    break
                elif old in command:
                    updated_parameters["command"] = command.replace(old, patch.new)
                    logger.info(
                        "Command patch applied (partial match): %s -> %s",
                        command, updated_parameters["command"],
                    )
                    matched = True
                    break
            if not matched and suggestion.commands:
                logger.warning(
                    "No command patch matched failed command: %s", command
                )

        # Remove invalid parameter for append_file
        if step.action.value == "append_file" and "goal" in updated_parameters:
            updated_parameters.pop("goal")

        return step.model_copy(
            update={
                "parameters": updated_parameters,
            }
        )

    def apply_dependency_patches(
        self,
        suggestion: DebugSuggestion,
        container,
    ) -> None:
        """
        Install AI-suggested system/package dependencies
        inside the running sandbox container.
        """
        if not suggestion.dependencies or container is None:
            return

        for dep in suggestion.dependencies:
            manager = dep.manager or "apt-get"

            if manager.startswith("apt-get"):
                install_cmd = f"apt-get update && apt-get install -y {dep.package}"
            elif manager == "pip":
                install_cmd = f"pip install {dep.package}"
            elif manager == "npm":
                install_cmd = f"npm install -g {dep.package}"
            else:
                install_cmd = f"{manager} install {dep.package}"

            logger.info("Installing dependency: %s", install_cmd)
            result = container.execute(install_cmd, cwd=None, timeout=120)

            if getattr(result, "exit_code", 1) != 0:
                logger.error(
                    "Dependency install failed: %s | stderr=%s",
                    dep.package,
                    getattr(result, "stderr", ""),
                )

    def restart_dev_server(
        self,
        cwd: str,
        container,
        start_command: str = "npm run dev",
    ) -> None:
        """
        Kill any running dev server process for this project and
        restart it, so file patches take effect immediately instead
        of relying on Docker bind-mount hot-reload.
        """
        if container is None or not cwd:
            return

        logger.info("Restarting dev server in %s after patch...", cwd)

        kill_cmd = (
            "kill -9 $(ps aux | grep '[n]ode' | awk '{print $2}') 2>/dev/null; "
            "true"
        )
        container.execute(kill_cmd, cwd=None, timeout=15)

        restart_cmd = f"setsid {start_command} > server.log 2>&1 &"
        container.execute(restart_cmd, cwd=cwd, timeout=15)