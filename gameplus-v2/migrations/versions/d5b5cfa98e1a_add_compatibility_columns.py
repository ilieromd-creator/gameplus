"""Add compatibility columns

Revision ID: d5b5cfa98e1a
Revises: c4a4bfa87f09
Create Date: 2026-05-23 08:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd5b5cfa98e1a'
down_revision = 'c4a4bfa87f09'
branch_labels = None
depends_on = None


def upgrade():
    # users.last_seen
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('last_seen', sa.DateTime(), nullable=True))

    # tournament_participants.group_name
    with op.batch_alter_table('tournament_participants', schema=None) as batch_op:
        batch_op.add_column(sa.Column('group_name', sa.String(length=10), nullable=True))

    # tournaments.sponsor1_link, tournaments.sponsor2_link
    with op.batch_alter_table('tournaments', schema=None) as batch_op:
        batch_op.add_column(sa.Column('sponsor1_link', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('sponsor2_link', sa.String(length=255), nullable=True))

    # notifications.action_url
    with op.batch_alter_table('notifications', schema=None) as batch_op:
        batch_op.add_column(sa.Column('action_url', sa.String(length=255), nullable=True))


def downgrade():
    with op.batch_alter_table('notifications', schema=None) as batch_op:
        batch_op.drop_column('action_url')

    with op.batch_alter_table('tournaments', schema=None) as batch_op:
        batch_op.drop_column('sponsor2_link')
        batch_op.drop_column('sponsor1_link')

    with op.batch_alter_table('tournament_participants', schema=None) as batch_op:
        batch_op.drop_column('group_name')

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('last_seen')
