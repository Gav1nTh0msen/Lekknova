"""add default to food_logs logged_at

Revision ID: 63b87b3cfeb8
Revises: fcc59cee8d6e
Create Date: 2026-12-17 19:49:59.046190

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '63b87b3cfeb8'
down_revision: Union[str, Sequence[str], None] = 'fcc59cee8d6e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
