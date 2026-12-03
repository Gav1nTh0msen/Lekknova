"""add default now to user timestamps

Revision ID: 3ad7ce232608
Revises: 3898fbf8a28c
Create Date: 2026-12-02 23:34:14.140011

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3ad7ce232608'
down_revision: Union[str, Sequence[str], None] = '3898fbf8a28c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("users", "created_at", server_default=sa.text("now()"))
    op.alter_column("users", "updated_at", server_default=sa.text("now()"))


def downgrade() -> None:
    op.alter_column("users", "updated_at", server_default=None)
    op.alter_column("users", "created_at", server_default=None)
