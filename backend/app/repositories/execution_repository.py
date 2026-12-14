from app.models.execution import Execution
from sqlalchemy.orm import Session


class ExecutionRepository:
    """
    Repository responsible for CRUD operations
    on Execution records.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, execution: Execution) -> Execution:
        self.db.add(execution)
        self.db.commit()
        self.db.refresh(execution)
        return execution

    def get_by_id(self, execution_id: int) -> Execution | None:
        return self.db.query(Execution).filter(Execution.id == execution_id).first()

    def get_by_id_for_user(self, execution_id: int, user_id: int) -> Execution | None:
        return (
            self.db.query(Execution)
            .filter(Execution.id == execution_id, Execution.user_id == user_id)
            .first()
        )

    def list_all(self) -> list[Execution]:
        return self.db.query(Execution).order_by(Execution.created_at.desc()).all()

    def list_by_user(self, user_id: int) -> list[Execution]:
        return (
            self.db.query(Execution)
            .filter(Execution.user_id == user_id)
            .order_by(Execution.created_at.desc())
            .all()
        )

    def list_workspace_paths_by_user(self, user_id: int) -> list[str]:
        rows = (
            self.db.query(Execution.workspace_path)
            .filter(Execution.user_id == user_id, Execution.workspace_path.isnot(None))
            .all()
        )
        return [r[0] for r in rows]

    def get_by_workspace_path_for_user(
        self, workspace_path: str, user_id: int
    ) -> Execution | None:
        return (
            self.db.query(Execution)
            .filter(
                Execution.workspace_path == workspace_path,
                Execution.user_id == user_id,
            )
            .first()
        )

    def get_by_session_id_for_user(
        self, session_id: str, user_id: int
    ) -> Execution | None:
        return (
            self.db.query(Execution)
            .filter(Execution.session_id == session_id, Execution.user_id == user_id)
            .order_by(Execution.created_at.desc())
            .first()
        )

    def update(self, execution: Execution) -> Execution:
        self.db.commit()
        self.db.refresh(execution)
        return execution

    def delete(self, execution: Execution) -> None:
        self.db.delete(execution)
        self.db.commit()
