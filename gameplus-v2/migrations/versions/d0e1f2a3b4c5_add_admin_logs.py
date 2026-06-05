"""Add admin_logs table for admin action audit trail

Revision ID: d0e1f2a3b4c5
Revises: c9d0e1f2a3b4
Create Date: 2026-05-31 14:00:00.000000

CONTEXT:
  Adaugă tabelul pentru jurnalul de acțiuni administrative (audit log).
  Înregistrează cine (admin) a făcut ce acțiune (ban, GP, delete, etc.).
"""

from alembic import op
import sqlalchemy as sa

revision = 'd0e1f2a3b4c5'
down_revision = 'c9d0e1f2a3b4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'admin_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('admin_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(length=50), nullable=False),
        sa.Column('target_type', sa.String(length=30), nullable=True),
        sa.Column('target_id', sa.Integer(), nullable=True),
        sa.Column('details', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['admin_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('admin_logs', schema=None) as batch_op:
        batch_op.create_index('ix_admin_logs_admin_id', ['admin_id'], unique=False)
        batch_op.create_index('ix_admin_logs_created_at', ['created_at'], unique=False)


def downgrade():
    with op.batch_alter_table('admin_logs', schema=None) as batch_op:
        batch_op.drop_index('ix_admin_logs_created_at')
        batch_op.drop_index('ix_admin_logs_admin_id')
    op.drop_table('admin_logs')
