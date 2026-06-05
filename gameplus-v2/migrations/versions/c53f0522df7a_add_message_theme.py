"""Add message_theme

Revision ID: c53f0522df7a
Revises: e1f2a3b4c5d6
Create Date: 2026-06-03 08:33:15.519250

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c53f0522df7a'
down_revision = 'e1f2a3b4c5d6'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('message_theme', sa.String(length=50), nullable=True))

def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('message_theme')
