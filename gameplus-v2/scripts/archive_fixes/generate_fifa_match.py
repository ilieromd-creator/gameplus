import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import Tournament, User, Match
from datetime import datetime

app = create_app()
with app.app_context():
    # Find whoami
    u1 = User.query.filter_by(username="whoami").first()
    if not u1:
        print("User whoami nu a fost gasit in baza de date!")
        sys.exit(1)
        
    u2 = User.query.filter(User.username != "whoami").first()
    if not u2:
        print("Nu am gasit alt utilizator. Creez unul fictiv...")
        u2 = User(username="FifaPro99", email="fifa@test.com", level=10, xp=1500)
        u2.set_password("parola")
        db.session.add(u2)
        db.session.commit()
        
    # Find or create a FIFA tournament
    t = Tournament.query.filter_by(game="ea fc 25").first()
    if not t:
        print("Nu am gasit un turneu FIFA. Creez unul...")
        t = Tournament(name="Cupa de Toamnă EA FC", game="ea fc 25", type="solo", status="ongoing", max_teams=16, created_by=u1.id)
        db.session.add(t)
        db.session.commit()
        
    # Create a match
    m = Match(
        tournament_id=t.id, 
        round=1, 
        match_number=1, 
        user1_id=u1.id, 
        user2_id=u2.id, 
        status="completed", 
        score1=3, 
        score2=1,
        completed_at=datetime.utcnow()
    )
    db.session.add(m)
    db.session.commit()
    print(f"Meci FIFA generat cu succes: {u1.username} {m.score1} - {m.score2} {u2.username} (in turneul {t.name})")
