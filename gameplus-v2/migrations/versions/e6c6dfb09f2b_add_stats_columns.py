"""add stats columns

Revision ID: e6c6dfb09f2b
Revises: d5b5cfa98e1a
Create Date: 2026-05-23 09:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.orm import Session

# revision identifiers, used by Alembic.
revision = 'e6c6dfb09f2b'
down_revision = 'd5b5cfa98e1a'
branch_labels = None
depends_on = None


def upgrade():
    # 1. Add columns
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('wins', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('losses', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('trophies_count', sa.Integer(), nullable=True, server_default='0'))

    with op.batch_alter_table('teams', schema=None) as batch_op:
        batch_op.add_column(sa.Column('wins', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('losses', sa.Integer(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('trophies_count', sa.Integer(), nullable=True, server_default='0'))

    # 2. Backfill Data
    bind = op.get_bind()
    session = Session(bind=bind)
    
    # User backfill
    users = session.execute(sa.text("SELECT id FROM users")).fetchall()
    for (uid,) in users:
        # Trophies
        trophies = session.execute(sa.text("SELECT count(*) FROM user_tournaments_won WHERE user_id = :uid"), {'uid': uid}).scalar()
        
        # Matches wins/losses
        matches_as_p1 = session.execute(sa.text("SELECT winner_user_id FROM matches JOIN tournaments ON matches.tournament_id = tournaments.id WHERE tournaments.type = 'solo' AND matches.status = 'finished' AND matches.user1_id = :uid"), {'uid': uid}).fetchall()
        matches_as_p2 = session.execute(sa.text("SELECT winner_user_id FROM matches JOIN tournaments ON matches.tournament_id = tournaments.id WHERE tournaments.type = 'solo' AND matches.status = 'finished' AND matches.user2_id = :uid"), {'uid': uid}).fetchall()
        
        wins = 0
        losses = 0
        for (winner,) in matches_as_p1 + matches_as_p2:
            if winner == uid:
                wins += 1
            else:
                losses += 1
                
        # Also need to count team matches
        teams_u = session.execute(sa.text("SELECT team_id FROM team_members WHERE user_id = :uid"), {'uid': uid}).fetchall()
        for (tid,) in teams_u:
            t_matches_1 = session.execute(sa.text("SELECT winner_id FROM matches JOIN tournaments ON matches.tournament_id = tournaments.id WHERE tournaments.type != 'solo' AND matches.status = 'finished' AND matches.team1_id = :tid"), {'tid': tid}).fetchall()
            t_matches_2 = session.execute(sa.text("SELECT winner_id FROM matches JOIN tournaments ON matches.tournament_id = tournaments.id WHERE tournaments.type != 'solo' AND matches.status = 'finished' AND matches.team2_id = :tid"), {'tid': tid}).fetchall()
            
            for (winner,) in t_matches_1 + t_matches_2:
                if winner == tid:
                    wins += 1
                else:
                    losses += 1

        session.execute(sa.text("UPDATE users SET wins = :w, losses = :l, trophies_count = :t WHERE id = :uid"), {
            'w': wins, 'l': losses, 't': trophies, 'uid': uid
        })

    # Team backfill
    teams = session.execute(sa.text("SELECT id FROM teams")).fetchall()
    for (tid,) in teams:
        trophies = session.execute(sa.text("SELECT count(*) FROM team_tournaments_won WHERE team_id = :tid"), {'tid': tid}).scalar()
        
        matches_1 = session.execute(sa.text("SELECT winner_id FROM matches JOIN tournaments ON matches.tournament_id = tournaments.id WHERE tournaments.type != 'solo' AND matches.status = 'finished' AND matches.team1_id = :tid"), {'tid': tid}).fetchall()
        matches_2 = session.execute(sa.text("SELECT winner_id FROM matches JOIN tournaments ON matches.tournament_id = tournaments.id WHERE tournaments.type != 'solo' AND matches.status = 'finished' AND matches.team2_id = :tid"), {'tid': tid}).fetchall()
        
        wins = 0
        losses = 0
        for (winner,) in matches_1 + matches_2:
            if winner == tid:
                wins += 1
            else:
                losses += 1
                
        session.execute(sa.text("UPDATE teams SET wins = :w, losses = :l, trophies_count = :t WHERE id = :tid"), {
            'w': wins, 'l': losses, 't': trophies, 'tid': tid
        })
        
    session.commit()


def downgrade():
    with op.batch_alter_table('teams', schema=None) as batch_op:
        batch_op.drop_column('trophies_count')
        batch_op.drop_column('losses')
        batch_op.drop_column('wins')

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('trophies_count')
        batch_op.drop_column('losses')
        batch_op.drop_column('wins')
