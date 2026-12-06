"""add cycle_hours to reglaments

Revision ID: ed7862ae73a9
Revises: a2e9616533ea
Create Date: 2026-11-12 10:00:32.451472

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ed7862ae73a9'
down_revision: Union[str, None] = 'a2e9616533ea'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('reglaments', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'cycle_hours',
                sa.Integer(),
                nullable=False,
                server_default=sa.text('0')
            )
        )


def downgrade() -> None:
    with op.batch_alter_table('reglaments', schema=None) as batch_op:
        batch_op.drop_column('cycle_hours')