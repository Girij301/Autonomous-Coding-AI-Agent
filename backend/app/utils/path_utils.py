import re
from pathlib import Path

from app.core.config import WORKSPACE_DIR


def get_safe_path(
    relative_path: str,
    workspace: Path | None = None,
) -> Path:
    """
    Resolve a user-provided path safely inside the workspace.

    Args:
        relative_path: Path relative to the workspace.
        workspace: Optional workspace directory.
        Defaults to settings.WORKSPACE_DIR.

    Raises:
        ValueError: If the resolved path is outside the workspace.
    """

    workspace = (workspace or WORKSPACE_DIR).resolve()

    target = (workspace / relative_path).resolve()

    if workspace not in target.parents and target != workspace:
        raise ValueError("Path is outside the workspace.")

    return target


def slugify_task(task: str, max_words: int = 4) -> str:
    """
    Convert a user task description into a short,
    filesystem/URL-safe slug for naming executions.

    Example:
        "Set up a FastAPI backend with JWT auth"
        -> "set-up-a-fastapi"
    """

    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", task).strip().lower()
    words = cleaned.split()[:max_words]
    slug = "-".join(words)

    return slug or "execution"
