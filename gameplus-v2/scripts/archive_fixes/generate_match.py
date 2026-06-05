import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import Tournament, User, Match

app = create_app()
with app.app_context():
    # Find or create users first
    users = User.query.limit(2).all()
    if len(users) < 2:
        print("Not enough users. Creating dummy users...")
        u1 = User.query.filter_by(username="SniperAlex").first()
        if not u1:
            u1 = User(username="SniperAlex", email="alex@test.com", level=5, xp=450)
            u1.set_password("parola")
            db.session.add(u1)
            
        u2 = User.query.filter_by(username="CyberGamer").first()
        if not u2:
            u2 = User(username="CyberGamer", email="cyber@test.com", level=3, xp=200)
            u2.set_password("parola")
            db.session.add(u2)
            
        db.session.commit()
        u1 = User.query.filter_by(username="SniperAlex").first()
        u2 = User.query.filter_by(username="CyberGamer").first()
    else:
        u1 = users[0]
        u2 = users[1]
        
    # Find or create a tournament
    t = Tournament.query.first()
    if not t:
        print("No tournament found. Creating a dummy tournament...")
        t = Tournament(name="Cupa de Test", game="cs2", type="solo", status="ongoing", max_teams=8, created_by=u1.id)
        db.session.add(t)
        db.session.commit()
        
    # Create a match
    m = Match(tournament_id=t.id, round=1, match_number=1, user1_id=u1.id, user2_id=u2.id, status="live", score1=10, score2=8)
    db.session.add(m)
    db.session.commit()
    print(f"Creat meci LIVE între {u1.username} și {u2.username} în turneul {t.name}")
