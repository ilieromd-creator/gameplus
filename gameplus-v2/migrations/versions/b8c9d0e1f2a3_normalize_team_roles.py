"""Normalize team member roles to standard lowercase values

Revision ID: b8c9d0e1f2a3
Revises: a7b8c9d0e1f2
Create Date: 2026-05-31 12:00:00.000000

CONTEXT:
  Rolurile membrilor de echipă erau inconsistente: codul vechi folosea
  uneori valori românești ('Căpitan', 'Jucător', 'Rezervă', 'Coach') prin
  funcția change_role, și valori englezești ('leader', 'player', 'captain')
  la creare/invitare.

  Sistemul de roster 4+2 are nevoie de valori standard. Această migrare
  normalizează datele existente:
    'Căpitan'  → 'captain'
    'Jucător'  → 'player'
    'Rezervă'  → 'sub'
    'Coach'    → 'coach'
  ('leader' rămâne neschimbat — e fondatorul echipei.)

  Operația e sigură (doar UPDATE pe valori cunoscute).
"""

from alembic import op
import sqlalchemy as sa

revision = 'b8c9d0e1f2a3'
down_revision = 'a7b8c9d0e1f2'
branch_labels = None
depends_on = None


ROLE_MAP = {
    'Căpitan': 'captain',
    'Jucător': 'player',
    'Rezervă': 'sub',
    'Coach': 'coach',
}


def upgrade():
    bind = op.get_bind()
    for old_role, new_role in ROLE_MAP.items():
        bind.execute(
            sa.text("UPDATE team_members SET role = :new WHERE role = :old"),
            {'new': new_role, 'old': old_role}
        )


def downgrade():
    bind = op.get_bind()
    # Revenim la valorile românești (best-effort)
    reverse = {v: k for k, v in ROLE_MAP.items()}
    for new_role, old_role in reverse.items():
        bind.execute(
            sa.text("UPDATE team_members SET role = :old WHERE role = :new"),
            {'old': old_role, 'new': new_role}
        )
