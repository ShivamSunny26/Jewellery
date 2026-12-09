"""Normalize legacy rate unit labels to the shop's per-10-gram convention.

Revision ID: d4e8b9f0a712
Revises: c3f8a6d2b901
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "d4e8b9f0a712"
down_revision: Union[str, Sequence[str], None] = "c3f8a6d2b901"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Correct only the descriptive unit; rate amounts remain untouched."""
    bind = op.get_bind()
    if "rates" not in sa.inspect(bind).get_table_names():
        return
    bind.execute(
        sa.text(
            """
            UPDATE rates
            SET unit = 'per 10 grams'
            WHERE lower(coalesce(unit, '')) IN ('per gram', 'gram', '1 gram')
            """
        )
    )


def downgrade() -> None:
    """Keep the corrected metadata; restoring the incorrect label is unsafe."""
    pass
