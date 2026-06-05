"""add elo and streaks

Revision ID: 8f2b3a1c9e4d
Revises: e6c6dfb09f2b
Create Date: 2026-05-23 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '8f2b3a1c9e4d'
down_revision = 'e6c6dfb09f2b'
branch_labels = None
depends_on = None

def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('elo_rating', sa.Integer(), nullable=True, server_default='1000'))
        batch_op.add_column(sa.Column('current_win_streak', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('highest_win_streak', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('city', sa.String(length=100), nullable=True, server_default=''))

    with op.batch_alter_table('teams', schema=None) as batch_op:
        batch_op.add_column(sa.Column('elo_rating', sa.Integer(), nullable=True, server_default='1000'))
        batch_op.add_column(sa.Column('current_win_streak', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('highest_win_streak', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('city', sa.String(length=100), nullable=True, server_default=''))

def downgrade():
    with op.batch_alter_table('teams', schema=None) as batch_op:
        batch_op.drop_column('city')
        batch_op.drop_column('highest_win_streak')
        batch_op.drop_column('current_win_streak')
        batch_op.drop_column('elo_rating')

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('city')
        batch_op.drop_column('highest_win_streak')
        batch_op.drop_column('current_win_streak')
        batch_op.drop_column('elo_rating')
