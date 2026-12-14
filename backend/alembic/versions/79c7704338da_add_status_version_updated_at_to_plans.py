"""add status version updated_at to plans

Revision ID: 79c7704338da
Revises: ad565440f214
Create Date: 2026-07-28 19:52:42.525863

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "79c7704338da"
down_revision: Union[str, Sequence[str], None] = "ad565440f214"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "plans",
        sa.Column("status", sa.String(), nullable=False, server_default="draft"),
    )
    op.add_column(
        "plans", sa.Column("version", sa.Integer(), nullable=False, server_default="1")
    )
    op.add_column("plans", sa.Column("updated_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("plans", "updated_at")
    op.drop_column("plans", "version")
    op.drop_column("plans", "status")
