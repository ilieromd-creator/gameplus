import sys
import os
import random

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, Tournament, TournamentParticipant, Match

app = create_app()

REAL_SOLO_PLAYERS = [
    "Tekkz",
    "MSDossary",
    "MoAuba",
    "Nicolas99fc",
    "Gorilla",
    "RBLZ_Umut",
    "Matias",
    "Phzin"
]

SOLO_TOURNAMENTS = [
    "EA FC Pro Open 2026",
    "eChampions League Finals",
    "FIFA eWorld Cup 2026",
    "DreamHack FC Open"
]

def run_simulation():
    with app.app_context():
        print("ÃŽncepem simularea turneului 1v1 cu date reale (mockups)...")
        
        creator = User.query.first()
        if not creator:
            print("Eroare: Nu existÄƒ niciun utilizator.")
            return

        users = []
        for p_name in REAL_SOLO_PLAYERS:
            user = User.query.filter_by(username=p_name).first()
            if not user:
                user = User(username=p_name, email=f'{p_name.lower()}@gameplus.com')
                user.set_password('password123')
                db.session.add(user)
                db.session.flush()
            users.append(user)
            
        if creator not in users:
            users[0] = creator
            
        tournament_name = random.choice(SOLO_TOURNAMENTS)
        tourney = Tournament(
            name=tournament_name,
            game='EA FC 26',
            type='solo', 
            format='single_elimination',
            max_teams=8,
            prize_pool='a‚¬500,000',
            description='Cel mai important turneu 1v1 internaÈ›ional.',
            created_by=creator.id,
            status='registration'
        )
        db.session.add(tourney)
        db.session.flush()
        
        for user in users:
            participant = TournamentParticipant(
                tournament_id=tourney.id,
                user_id=user.id,
                team_id=None
            )
            db.session.add(participant)
            
        db.session.commit()
        
        success = tourney.generate_bracket()
        if success:
            print(f"Turneul SOLO '{tournament_name}' (ID: {tourney.id}) a fost creat cu succes!")
            
            matches = Match.query.filter_by(tournament_id=tourney.id, round=1).all()
            for m in matches:
                if m.user1_id and m.user2_id:
                    m.score1 = random.choice([3, 2, 1, 0])
                    m.score2 = random.choice([3, 2, 1, 0])
                    while m.score1 == m.score2:
                        m.score2 = random.choice([3, 2, 1, 0])
                        
                    m.winner_user_id = m.user1_id if m.score1 > m.score2 else m.user2_id
                    m.status = 'finished'
            
            db.session.commit()
            print("Am simulat È™i jucat Runda 1 (sferturi de finalÄƒ).")
        else:
            print("A apÄƒrut o eroare la generarea meciurilor.")

if __name__ == '__main__':
    run_simulation()

