"""add project_code to posts table

Revision ID: 9b026ca5660f
Revises: bbbc1b36fb11
Create Date: 2025-08-14 17:12:02.699670

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9b026ca5660f'
down_revision: Union[str, None] = 'bbbc1b36fb11'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts', sa.Column('project_code', sa.String(), nullable=True))

def downgrade() -> None:
    op.drop_column('posts', 'project_code')
