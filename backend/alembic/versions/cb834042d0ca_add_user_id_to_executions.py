"""add user_id to executions

Revision ID: cb834042d0ca
Revises: af850b9c652f
Create Date: 2026-07-25 22:34:16.699988

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "cb834042d0ca"
down_revision: Union[str, Sequence[str], None] = "af850b9c652f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 1. Add as nullable first, so existing rows aren't rejected
    op.add_column("executions", sa.Column("user_id", sa.Integer(), nullable=True))

    # 2. Backfill existing executions — no reliable owner info existed before,
    #    so assigning all legacy executions to user id 7
    op.execute("UPDATE executions SET user_id = 7 WHERE user_id IS NULL")

    # 3. Now enforce NOT NULL
    op.alter_column("executions", "user_id", nullable=False)

    op.create_index(
        op.f("ix_executions_user_id"), "executions", ["user_id"], unique=False
    )
    op.create_foreign_key(
        "fk_executions_user_id_users", "executions", "users", ["user_id"], ["id"]
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("fk_executions_user_id_users", "executions", type_="foreignkey")
    op.drop_index(op.f("ix_executions_user_id"), table_name="executions")
    op.drop_column("executions", "user_id")
