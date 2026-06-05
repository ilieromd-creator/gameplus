"""Add shop_transactions table for purchase history

Revision ID: e1f2a3b4c5d6
Revises: d0e1f2a3b4c5
Create Date: 2026-06-01 10:00:00.000000

CONTEXT:
  Adaugă tabelul pentru istoricul de tranzacții din magazin.
  Înregistrează fiecare achiziție (cine, ce articol, preț, când),
  permițând statistici și transparență imposibile doar cu purchased_items JSON.
"""

from alembic import op
import sqlalchemy as sa

revision = 'e1f2a3b4c5d6'
down_revision = 'd0e1f2a3b4c5'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'shop_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('item_id', sa.String(length=50), nullable=False),
        sa.Column('item_name', sa.String(length=100), nullable=False),
        sa.Column('item_type', sa.String(length=30), nullable=True),
        sa.Column('price', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('shop_transactions', schema=None) as batch_op:
        batch_op.create_index('ix_shop_transactions_user_id', ['user_id'], unique=False)
        batch_op.create_index('ix_shop_transactions_created_at', ['created_at'], unique=False)


def downgrade():
    with op.batch_alter_table('shop_transactions', schema=None) as batch_op:
        batch_op.drop_index('ix_shop_transactions_created_at')
        batch_op.drop_index('ix_shop_transactions_user_id')
    op.drop_table('shop_transactions')
