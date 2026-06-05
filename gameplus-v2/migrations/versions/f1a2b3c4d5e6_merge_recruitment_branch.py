"""Merge branch ba3dfa6e33ef into main migration chain

Revision ID: f1a2b3c4d5e6
Revises: 8f2b3a1c9e4d, ba3dfa6e33ef
Create Date: 2026-05-30 12:00:00.000000

CONTEXT:
  Două migrări aveau același down_revision (c4a4bfa87f09), creând
  o bifurcație în lanț:
    c4a4bfa87f09
       ├── d5b5cfa98e1a (add_compatibility_columns) ← lanțul principal
       │       └── e6c6dfb09f2b → 8f2b3a1c9e4d  ← HEAD principal
       └── ba3dfa6e33ef (add_recruitment_posts)   ← ramură orfană

  Această migrare de merge unește ambele capete într-un singur HEAD,
  fără a modifica schema (ba3dfa6e33ef opera pe o coloană deja
  adăugată de d5b5cfa98e1a).
"""

from alembic import op
import sqlalchemy as sa

revision = 'f1a2b3c4d5e6'
down_revision = ('8f2b3a1c9e4d', 'ba3dfa6e33ef')
branch_labels = None
depends_on = None


def upgrade():
    # Această migrare de merge nu face modificări de schemă.
    # ba3dfa6e33ef altera group_name dintr-un tip în altul (TEXT → String(10)),
    # dar coloana a fost deja creată corect ca String(10) de d5b5cfa98e1a,
    # deci nu este nevoie de nicio operație suplimentară.
    pass


def downgrade():
    # Nu există operații de rollback pentru un merge.
    pass
