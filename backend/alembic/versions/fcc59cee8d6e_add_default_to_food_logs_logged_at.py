"""add default to food_logs logged_at

Revision ID: fcc59cee8d6e
Revises: 55af0d9cb078
Create Date: 2026-12-17 16:49:39.289743

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fcc59cee8d6e'
down_revision: Union[str, Sequence[str], None] = '55af0d9cb078'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
