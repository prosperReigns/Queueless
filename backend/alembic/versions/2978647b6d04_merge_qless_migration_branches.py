"""merge Qless migration branches

Revision ID: 2978647b6d04
Revises: 4fbb683d678d, e6f2a9c4d810
Create Date: 2026-12-06 18:40:00.913053

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2978647b6d04'
down_revision: Union[str, None] = ('4fbb683d678d', 'e6f2a9c4d810')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
