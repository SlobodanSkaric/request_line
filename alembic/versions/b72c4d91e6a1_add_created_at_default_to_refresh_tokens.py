"""add created_at default to refresh_tokens

Revision ID: b72c4d91e6a1
Revises: 72b2173ba69a
Create Date: 2026-11-28

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b72c4d91e6a1"
down_revision: str | Sequence[str] | None = "72b2173ba69a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "refresh_tokens",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        server_default=sa.text("now()"),
    )


def downgrade() -> None:
    op.alter_column(
        "refresh_tokens",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        server_default=None,
    )
