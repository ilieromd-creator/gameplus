"""
Configurare pytest pentru testele API mobile (/api/v1).

Rulează:
    pip install pytest
    cd gameplus-v2
    pytest -v

Testele folosesc o bază SQLite temporară, dezactivează seed-ul de date și
izolează stratul SocketIO (emit -> no-op), ca să fie rapide și deterministe.
"""
import os
import tempfile

# IMPORTANT: variabilele trebuie setate ÎNAINTE de importul aplicației,
# fiindcă config.py citește mediul la import.
_DB_FD, _DB_PATH = tempfile.mkstemp(suffix='.db')
os.environ['FLASK_CONFIG'] = 'development'
os.environ.setdefault('SECRET_KEY', 'test-secret-key')
os.environ['AUTO_CREATE_DB'] = 'false'
os.environ['SEED_DEFAULT_DATA'] = 'false'
os.environ['DATABASE_URL'] = f'sqlite:///{_DB_PATH}'

import pytest
from app import create_app, db as _db
from app import socketio as _socketio
from app import limiter as _limiter


@pytest.fixture
def app():
    application = create_app('development')
    application.config['RATELIMIT_ENABLED'] = False
    _limiter.enabled = False  # dezactivează rate-limit în teste
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture(autouse=True)
def _no_socket(monkeypatch):
    """Izolează testele de SocketIO — emiterile devin no-op."""
    monkeypatch.setattr(_socketio, 'emit', lambda *a, **k: None)


# ─── Helperi pentru date de test ──────────────────────────

@pytest.fixture
def make_user(app):
    from app.models import User

    def _make(username, email=None, password='pass1234'):
        u = User(username=username, email=email or f'{username}@test.com')
        u.set_password(password)
        _db.session.add(u)
        _db.session.commit()
        return u
    return _make


@pytest.fixture
def make_team(app):
    from app.models import Team, TeamMember

    def _make(owner, name, tag='TAG', game='cs2', add_leader=True):
        t = Team(name=name, tag=tag, game=game, owner_id=owner.id)
        _db.session.add(t)
        _db.session.commit()
        if add_leader:
            m = TeamMember(team_id=t.id, user_id=owner.id, role='leader')
            _db.session.add(m)
            _db.session.commit()
        return t
    return _make


@pytest.fixture
def add_member(app):
    from app.models import TeamMember

    def _add(team, user, role='Jucător'):
        m = TeamMember(team_id=team.id, user_id=user.id, role=role)
        _db.session.add(m)
        _db.session.commit()
        return m
    return _add


@pytest.fixture
def make_tournament(app):
    from app.models import Tournament

    def _make(creator, game='cs2', map_pool='', fmt='single_elimination', ttype='team', best_of=1):
        t = Tournament(name=f'T-{game}-{creator.id}', game=game, created_by=creator.id,
                       map_pool=map_pool, format=fmt, type=ttype, best_of=best_of)
        _db.session.add(t)
        _db.session.commit()
        return t
    return _make


@pytest.fixture
def make_match(app):
    from app.models import Match

    def _make(tournament, team1, team2, rnd=1, num=1):
        m = Match(tournament_id=tournament.id, round=rnd, match_number=num,
                  team1_id=team1.id, team2_id=team2.id, status='upcoming')
        _db.session.add(m)
        _db.session.commit()
        return m
    return _make
