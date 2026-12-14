from abc import ABC, abstractmethod
from pathlib import Path


class BaseExecutor(ABC):
    """
    Abstract base class for command executors.

    Every executor (Local, Docker, SSH, etc.)
    must implement the run() method.
    """

    @abstractmethod
    def run(
        self,
        command: str,
        cwd: str = ".",
        timeout: int = 60,
        workspace: Path | None = None,
    ) -> dict:

        pass
