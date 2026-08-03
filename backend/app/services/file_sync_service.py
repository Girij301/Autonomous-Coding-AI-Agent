from pathlib import Path

from app.models.files import GeneratedFile
from app.repositories.file_repository import FileRepository
from app.services.storage_service import storage_service
from sqlalchemy.orm import Session


class FileSyncService:
    """
    Syncs files written to the local workspace (during execution)
    up to object storage, recording metadata in Postgres.
    """

    def __init__(self, db: Session):
        self.repo = FileRepository(db)

    EXCLUDED_DIR_NAMES = {
        "node_modules",
        ".git",
        "venv",
        ".venv",
        "__pycache__",
        ".next",
        "dist",
        "build",
    }

    def sync_execution_files(
        self, user_id: int, execution_id: int, workspace: Path
    ) -> list[GeneratedFile]:
        synced: list[GeneratedFile] = []

        for path in workspace.rglob("*"):
            if not path.is_file():
                continue

            relative = path.relative_to(workspace)

            if any(part in self.EXCLUDED_DIR_NAMES for part in relative.parts):
                continue
            data = path.read_bytes()

            storage_key = storage_service.build_key(
                user_id=user_id,
                execution_id=execution_id,
                filename=str(relative),
            )

            # Skip re-upload if this exact file was already synced
            try:
                # Skip re-upload if this exact file was already synced
                existing = self.repo.get_by_storage_key(storage_key)
                if existing:
                    continue

                storage_service.upload(storage_key, data)

                file_record = GeneratedFile(
                    user_id=user_id,
                    execution_id=execution_id,
                    filename=str(relative),
                    storage_key=storage_key,
                    content_type=None,
                    size_bytes=len(data),
                    checksum=storage_service.compute_checksum(data),
                )

                synced.append(self.repo.create(file_record))

            except Exception:
                self.repo.db.rollback()
                raise

        return synced
