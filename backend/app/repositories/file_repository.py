from app.models.files import GeneratedFile
from sqlalchemy.orm import Session


class FileRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, file: GeneratedFile) -> GeneratedFile:
        self.db.add(file)
        self.db.commit()
        self.db.refresh(file)
        return file

    def get_by_id(self, file_id: int) -> GeneratedFile | None:
        return self.db.query(GeneratedFile).filter(GeneratedFile.id == file_id).first()

    def list_by_execution(self, execution_id: int) -> list[GeneratedFile]:
        return (
            self.db.query(GeneratedFile)
            .filter(GeneratedFile.execution_id == execution_id)
            .all()
        )

    def list_by_user(self, user_id: int) -> list[GeneratedFile]:
        return (
            self.db.query(GeneratedFile)
            .filter(GeneratedFile.user_id == user_id)
            .order_by(GeneratedFile.created_at.desc())
            .all()
        )

    def get_by_storage_key(self, storage_key: str) -> GeneratedFile | None:
        return (
            self.db.query(GeneratedFile)
            .filter(GeneratedFile.storage_key == storage_key)
            .first()
        )
