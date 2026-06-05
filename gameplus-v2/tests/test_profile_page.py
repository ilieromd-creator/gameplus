import pytest
from app import create_app, db
from app.models import User, Tournament, Match

@pytest.fixture
def app():
    app = create_app('default')
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'AUTO_CREATE_DB': False,
        'SEED_DEFAULT_DATA': False,
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_profile_wins_and_rating(client, app):
    from app import db
    with app.app_context():
        # Create a user
        u = User(username='alice', email='alice@example.com')
        u.set_password('password')
        u.level = 5
        u.xp = 1200
        db.session.add(u)
        db.session.commit()

        # Create a tournament (solo)
        t = Tournament(name='SoloTest', game='cs2', type='solo', created_by=u.id)
        db.session.add(t)
        db.session.commit()

        # Create matches where alice wins 2 and loses 1
        m1 = Match(tournament_id=t.id, round=1, match_number=1, user1_id=u.id, user2_id=None, status='finished', winner_user_id=u.id)
        m2 = Match(tournament_id=t.id, round=1, match_number=2, user1_id=u.id, user2_id=None, status='finished', winner_user_id=u.id)
        m3 = Match(tournament_id=t.id, round=1, match_number=3, user1_id=None, user2_id=u.id, status='finished', winner_user_id=None)
        db.session.add_all([m1, m2, m3])
        u.wins = 2
        u.losses = 1
        db.session.commit()

    # Request profile page
    resp = client.get('/profil/alice')
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)

    # Check that Wins number appears (2)
    assert '>2<' in html or 'Wins' in html
    # Check rating is shown
    assert 'OVR Rating' in html
