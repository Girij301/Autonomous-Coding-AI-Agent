from datetime import UTC, datetime

from app.core.database import Base
from sqlalchemy import Column, DateTime, Integer, String, Text


class Plan(Base):
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(String, index=True, nullable=False)

    user_task = Column(Text, nullable=False)

    plan = Column(Text, nullable=False)

    status = Column(String, default="draft", nullable=False)

    version = Column(Integer, default=1, nullable=False)

    created_at = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )
