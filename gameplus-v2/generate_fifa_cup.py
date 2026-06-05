import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import Tournament, User, TournamentParticipant, Match
from datetime import datetime
import random

app = create_app()
with app.app_context():
    # 1. Fetch whoami
    whoami = User.query.filter_by(username="whoami").first()
    if not whoami:
        print("Eroare: Userul 'whoami' nu exista.")
        sys.exit(1)

    # 2. Create 7 more dummy users if needed
    base_names = ["GamerPro", "FifaKing", "Striker99", "CR7Fan", "MessiGoat", "DribbleMaster", "EsportsT"]
    dummy_users = []
    
    for i, name in enumerate(base_names):
        u = User.query.filter_by(username=name).first()
        if not u:
            u = User(username=name, email=f"{name.lower()}@test.com", level=random.randint(1, 10), xp=random.randint(100, 1000))
            u.set_password("parola")
            db.session.add(u)
        dummy_users.append(u)
    
    db.session.commit()
    
    # 3. Create Tournament
    t = Tournament(
        name="Cupa de Test EA FC",
        game="ea fc 25",
        type="solo",
        format="single_elimination",
        max_teams=8,
        status="finished",
        created_by=whoami.id,
        winner_user_id=whoami.id
    )
    db.session.add(t)
    db.session.commit()
    
    # 4. Add participants
    all_players = [whoami] + dummy_users
    for idx, player in enumerate(all_players):
        tp = TournamentParticipant(
            tournament_id=t.id,
            user_id=player.id,
            seed=idx+1
        )
        db.session.add(tp)
    db.session.commit()
    
    print(f"S-a creat turneul '{t.name}' (ID: {t.id}) cu 8 participanti.")
    
    # 5. Generate Knockout Bracket manually for 8 players
    # Quarterfinals (Round 1)
    q1 = Match(tournament_id=t.id, round=1, match_number=1, user1_id=all_players[0].id, user2_id=all_players[1].id, status="finished", score1=3, score2=1, winner_user_id=all_players[0].id)
    q2 = Match(tournament_id=t.id, round=1, match_number=2, user1_id=all_players[2].id, user2_id=all_players[3].id, status="finished", score1=2, score2=0, winner_user_id=all_players[2].id)
    q3 = Match(tournament_id=t.id, round=1, match_number=3, user1_id=all_players[4].id, user2_id=all_players[5].id, status="finished", score1=4, score2=5, winner_user_id=all_players[5].id)
    q4 = Match(tournament_id=t.id, round=1, match_number=4, user1_id=all_players[6].id, user2_id=all_players[7].id, status="finished", score1=1, score2=2, winner_user_id=all_players[7].id)
    
    db.session.add_all([q1, q2, q3, q4])
    db.session.commit()
    
    # Semifinals (Round 2)
    s1 = Match(tournament_id=t.id, round=2, match_number=1, user1_id=q1.winner_user_id, user2_id=q2.winner_user_id, status="finished", score1=2, score2=1, winner_user_id=q1.winner_user_id)
    s2 = Match(tournament_id=t.id, round=2, match_number=2, user1_id=q3.winner_user_id, user2_id=q4.winner_user_id, status="finished", score1=0, score2=3, winner_user_id=q4.winner_user_id)
    
    db.session.add_all([s1, s2])
    db.session.commit()
    
    # Final (Round 3)
    f = Match(tournament_id=t.id, round=3, match_number=1, user1_id=s1.winner_user_id, user2_id=s2.winner_user_id, status="finished", score1=4, score2=3, winner_user_id=s1.winner_user_id)
    
    db.session.add(f)
    db.session.commit()
    
    print("S-au generat sferturile, semifinalele si finala!")
    print(f"Campionul este {whoami.username}!")
