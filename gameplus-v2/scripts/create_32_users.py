from app import create_app, db
from app.models import User, Tournament, TournamentParticipant, Match
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    # 1. Find or create tournament "effef"
    t = Tournament.query.filter_by(name='effef').first()
    if not t:
        print("Tournament 'effef' not found. Creating one...")
        creator = User.query.first()
        t = Tournament(
            name='effef', 
            game='cs2', 
            type='solo', 
            max_teams=32, 
            created_by=creator.id,
            status='registration'
        )
        db.session.add(t)
        db.session.commit()
    else:
        print(f"Found tournament 'effef' with ID {t.id}")
        t.max_teams = 32
        t.type = 'solo'
        t.status = 'registration'
        
        # Clear old participants and matches for a clean test
        TournamentParticipant.query.filter_by(tournament_id=t.id).delete()
        Match.query.filter_by(tournament_id=t.id).delete()
        db.session.commit()
        print("Cleared old participants and matches.")

    # 2. Create 32 test users
    users = []
    for i in range(1, 33):
        username = f"player_{i}"
        u = User.query.filter_by(username=username).first()
        if not u:
            u = User(
                username=username, 
                email=f"{username}@test.com", 
                password_hash=generate_password_hash('password'),
                avatar_file='default_user.png'
            )
            db.session.add(u)
        else:
            # If user exists, use it
            pass
        users.append(u)
    db.session.commit()
    print("Created 32 test users (or verified they exist).")

    # 3. Register users to tournament
    for u in users:
        # Check if already registered (should be cleared, but just in case)
        p = TournamentParticipant(tournament_id=t.id, user_id=u.id)
        db.session.add(p)
    db.session.commit()
    print("Registered 32 users to tournament.")

    # 4. Generate bracket
    print(f"Current participant count: {t.participant_count()}")
    if t.participant_count() >= 2:
        print("Generating bracket for 32 players...")
        t.generate_bracket()
        print("Bracket generated successfully!")
        
    db.session.commit()
    print("Done! 32 users are ready in tournament 'effef'.")
