from app import create_app, db
from app.models import User, Tournament, TournamentParticipant
from werkzeug.security import generate_password_hash
import random

app = create_app()
with app.app_context():
    # 1. Find tournament "effef"
    t = Tournament.query.filter_by(name='effef').first()
    if not t:
        print("Tournament 'effef' not found. Creating one...")
        # Find any user to be the creator
        creator = User.query.first()
        if not creator:
            print("No users found to create tournament!")
            exit()
        t = Tournament(
            name='effef', 
            game='cs2', 
            type='solo', 
            max_teams=4, 
            created_by=creator.id,
            status='registration'
        )
        db.session.add(t)
        db.session.commit()
        print(f"Created tournament 'effef' with ID {t.id}")
    else:
        print(f"Found tournament 'effef' with ID {t.id}")
        # Reset status to registration if it was something else for testing
        t.status = 'registration'
        db.session.commit()

    # 2. Create test users
    usernames = ['test_user_1', 'test_user_2', 'test_user_3', 'test_user_4']
    users = []
    for username in usernames:
        u = User.query.filter_by(username=username).first()
        if not u:
            u = User(
                username=username, 
                email=f"{username}@example.com", 
                password_hash=generate_password_hash('password'),
                avatar_file='default_user.png'
            )
            db.session.add(u)
            print(f"Created user {username}")
        else:
            print(f"User {username} already exists")
        users.append(u)
    db.session.commit()

    # 3. Register users to tournament
    for u in users:
        existing = TournamentParticipant.query.filter_by(tournament_id=t.id, user_id=u.id).first()
        if not existing:
            p = TournamentParticipant(tournament_id=t.id, user_id=u.id)
            db.session.add(p)
            print(f"Registered {u.username} to tournament {t.name}")
    db.session.commit()

    # 4. Generate bracket
    print(f"Current participant count: {t.participant_count()}")
    if t.participant_count() >= 2:
        print("Generating bracket...")
        # Clear old matches first to be sure
        from app.models import Match
        Match.query.filter_by(tournament_id=t.id).delete()
        db.session.commit()
        
        t.generate_bracket()
        print("Bracket generated successfully!")
        
    db.session.commit()
    print("Done! Test data ready.")
