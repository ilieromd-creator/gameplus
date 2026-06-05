import sys
import os
import random

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, Team, Tournament, TournamentParticipant, Match

app = create_app()

REAL_TEAMS = [
    {"name": "Natus Vincere", "tag": "NAVI", "player": "s1mple"},
    {"name": "FaZe Clan", "tag": "FaZe", "player": "ropz"},
    {"name": "Team Vitality", "tag": "VIT", "player": "ZywOo"},
    {"name": "G2 Esports", "tag": "G2", "player": "m0NESY"},
    {"name": "Team Spirit", "tag": "TS", "player": "donk"},
    {"name": "MOUZ", "tag": "MOUZ", "player": "siuhy"},
    {"name": "Virtus.pro", "tag": "VP", "player": "Jame"},
    {"name": "Astralis", "tag": "AST", "player": "device"}
]

TOURNAMENTS = [
    "PGL Major Copenhagen 2026",
    "IEM Katowice 2026",
    "BLAST Premier World Final",
    "ESL Pro League Season 20"
]

def run_simulation():
    with app.app_context():
        print("Începem simularea turneului cu date reale (mockups)...")
        
        creator = User.query.first()
        if not creator:
            print("Eroare: Nu există niciun utilizator în baza de date. Te rugăm să creezi un cont (admin) mai întâi.")
            return

        teams = []
        for index, t_data in enumerate(REAL_TEAMS):
            username = t_data["player"]
            team_name = t_data["name"]
            team_tag = t_data["tag"]
            
            user = User.query.filter_by(username=username).first()
            if not user:
                user = User(username=username, email=f'{username.lower()}@gameplus.com')
                user.set_password('password123')
                db.session.add(user)
                db.session.flush()
                
            team = Team.query.filter_by(name=team_name).first()
            if not team:
                team = Team(name=team_name, tag=team_tag, game='CS2', owner_id=user.id)
                db.session.add(team)
                db.session.flush()
                
            teams.append(team)
            
        tournament_name = random.choice(TOURNAMENTS)
        tourney = Tournament(
            name=tournament_name,
            game='CS2',
            type='team',
            format='single_elimination',
            max_teams=8,
            prize_pool='$1,250,000',
            description='Cel mai important turneu de Counter-Strike 2 al anului.',
            created_by=creator.id,
            status='registration'
        )
        db.session.add(tourney)
        db.session.flush()
        
        for team in teams:
            participant = TournamentParticipant(
                tournament_id=tourney.id,
                team_id=team.id,
                user_id=team.owner_id
            )
            db.session.add(participant)
            
        db.session.commit()
        
        success = tourney.generate_bracket()
        if success:
            print(f"Turneul '{tournament_name}' (ID: {tourney.id}) a fost creat cu succes!")
            
            matches = Match.query.filter_by(tournament_id=tourney.id, round=1).all()
            for m in matches:
                if m.team1_id and m.team2_id:
                    m.score1 = random.choice([13, 11, 9, 7])
                    m.score2 = random.choice([13, 11, 9, 7])
                    while m.score1 == m.score2:
                        m.score2 = random.choice([13, 11, 9, 7])
                        
                    # Fix scores logic for MR12 in CS2
                    if m.score1 > m.score2:
                        m.score1 = 13
                    else:
                        m.score2 = 13
                        
                    m.winner_id = m.team1_id if m.score1 > m.score2 else m.team2_id
                    m.status = 'finished'
            
            db.session.commit()
            print("Am simulat și jucat automat Runda 1 pentru tine (Format CS2 MR12).")
        else:
            print("A apărut o eroare la generarea meciurilor.")

if __name__ == '__main__':
    run_simulation()
