"""Add performance indexes on foreign keys and frequently queried columns

Revision ID: a7b8c9d0e1f2
Revises: f1a2b3c4d5e6
Create Date: 2026-05-31 10:00:00.000000

CONTEXT:
  Doar 4 coloane erau indexate din 50+ foreign keys. Coloanele cele mai
  filtrate (tournament_id 26x, user_id 25x, team_id 14x, match_id 12x)
  nu aveau index, ceea ce făcea query-urile lente pe măsură ce DB-ul crește.

  Această migrare adaugă indexuri pe:
  - Foreign keys folosite des în filter_by / join
  - Coloane de căutare (discord_id pentru login Discord)

  username și email au deja index implicit (unique=True), deci nu apar aici.

  Operația e sigură (non-destructivă) — CREATE INDEX nu modifică datele.
  Pe DB-uri mari poate dura câteva secunde per index.
"""

from alembic import op
import sqlalchemy as sa

revision = 'a7b8c9d0e1f2'
down_revision = 'f1a2b3c4d5e6'
branch_labels = None
depends_on = None


# (tabel, coloană) — indexul va fi numit automat ix_{tabel}_{coloană}
INDEXES = [
    ('notifications', 'user_id'),
    ('challenges', 'sender_id'),
    ('challenges', 'receiver_id'),
    ('friendships', 'user_id'),
    ('friendships', 'friend_id'),
    ('team_invites', 'team_id'),
    ('team_invites', 'user_id'),
    ('direct_messages', 'sender_id'),
    ('direct_messages', 'receiver_id'),
    ('organization_members', 'organization_id'),
    ('organization_members', 'user_id'),
    ('teams', 'owner_id'),
    ('teams', 'organization_id'),
    ('team_members', 'team_id'),
    ('team_members', 'user_id'),
    ('recruitment_posts', 'user_id'),
    ('recruitment_posts', 'team_id'),
    ('scrims', 'team_id'),
    ('tournaments', 'created_by'),
    ('tournament_participants', 'tournament_id'),
    ('tournament_participants', 'team_id'),
    ('tournament_participants', 'user_id'),
    ('br_matches', 'tournament_id'),
    ('br_match_scores', 'match_id'),
    ('br_match_scores', 'team_id'),
    ('br_match_scores', 'user_id'),
    ('matches', 'tournament_id'),
    ('matches', 'team1_id'),
    ('matches', 'team2_id'),
    ('matches', 'user1_id'),
    ('matches', 'user2_id'),
    ('tournament_chat_messages', 'tournament_id'),
    ('tournament_chat_messages', 'user_id'),
    ('tournament_media', 'tournament_id'),
    ('tournament_staff', 'tournament_id'),
    ('tournament_staff', 'user_id'),
    ('match_votes', 'match_id'),
    ('match_votes', 'user_id'),
    ('user_achievements', 'user_id'),
    ('match_reports', 'match_id'),
    ('match_reports', 'user_id'),
    ('activities', 'user_id'),
    ('users', 'discord_id'),
]


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    for table, column in INDEXES:
        index_name = f'ix_{table}_{column}'

        # Sărim peste indexurile care există deja (idempotent)
        existing = [ix['name'] for ix in inspector.get_indexes(table)]
        if index_name in existing:
            continue

        # batch_alter_table e necesar pentru SQLite (ALTER limitat)
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.create_index(index_name, [column], unique=False)


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    for table, column in INDEXES:
        index_name = f'ix_{table}_{column}'
        existing = [ix['name'] for ix in inspector.get_indexes(table)]
        if index_name not in existing:
            continue
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.drop_index(index_name)
