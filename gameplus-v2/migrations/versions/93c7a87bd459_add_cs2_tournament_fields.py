"""add_cs2_tournament_fields

Revision ID: 93c7a87bd459
Revises: dbf1e0e5aef4
Create Date: 2026-05-31 05:38:55.980431

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '93c7a87bd459'
down_revision = 'dbf1e0e5aef4'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('tournaments', schema=None) as batch_op:
        batch_op.add_column(sa.Column('min_team_size', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('max_team_size', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('registration_deadline_hours', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('pick_ban_format', sa.String(length=200), nullable=True))


def downgrade():
    with op.batch_alter_table('tournaments', schema=None) as batch_op:
        batch_op.drop_column('pick_ban_format')
        batch_op.drop_column('registration_deadline_hours')
        batch_op.drop_column('max_team_size')
        batch_op.drop_column('min_team_size')
