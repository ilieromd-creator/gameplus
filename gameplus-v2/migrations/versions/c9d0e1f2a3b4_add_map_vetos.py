"""Add map_vetos table for interactive map veto system

Revision ID: c9d0e1f2a3b4
Revises: b8c9d0e1f2a3
Create Date: 2026-05-31 13:00:00.000000

CONTEXT:
  Adaugă tabelul pentru sistemul de veto interactiv de hărți (pick/ban
  live, stil platformele profesioniste de CS2).

  Fiecare rând = o acțiune de veto (ban/pick/decider) făcută de un căpitan
  într-un meci. Ordinea e dată de coloana 'step'.
"""

from alembic import op
import sqlalchemy as sa

revision = 'c9d0e1f2a3b4'
down_revision = 'b8c9d0e1f2a3'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'map_vetos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('match_id', sa.Integer(), nullable=False),
        sa.Column('step', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(length=10), nullable=False),
        sa.Column('map_name', sa.String(length=50), nullable=False),
        sa.Column('team_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('match_id', 'step', name='_match_step_uc'),
    )
    with op.batch_alter_table('map_vetos', schema=None) as batch_op:
        batch_op.create_index('ix_map_vetos_match_id', ['match_id'], unique=False)
        batch_op.create_index('ix_map_vetos_team_id', ['team_id'], unique=False)


def downgrade():
    with op.batch_alter_table('map_vetos', schema=None) as batch_op:
        batch_op.drop_index('ix_map_vetos_team_id')
        batch_op.drop_index('ix_map_vetos_match_id')
    op.drop_table('map_vetos')
