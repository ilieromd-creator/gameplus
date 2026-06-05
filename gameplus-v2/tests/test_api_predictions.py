"""Teste pentru predicții/pariuri (/api/v1/predictions/active, /api/v1/predict/vote)."""


def _pending_match(db, make_user, make_team, make_tournament):
    owner = make_user('org_owner')
    ta = make_team(owner, 'PA', game='cs2')
    tb = make_team(make_user('o2'), 'PB', game='cs2')
    tour = make_tournament(owner, game='cs2')
    from app.models import Match
    m = Match(tournament_id=tour.id, round=1, match_number=1,
              team1_id=ta.id, team2_id=tb.id, status='pending')
    db.session.add(m)
    db.session.commit()
    return m


def test_active_predictions_lists_pending_match(client, make_user, make_team, make_tournament, db):
    m = _pending_match(db, make_user, make_team, make_tournament)
    u = make_user('voter')
    d = client.get(f'/api/v1/predictions/active/{u.id}').get_json()['data']
    ids = [x['id'] for x in d]
    assert m.id in ids
    entry = next(x for x in d if x['id'] == m.id)
    assert entry['user_prediction']['voted'] is False
    assert 'pct1' in entry and 'pct2' in entry


def test_vote_success_deducts_coins(client, make_user, make_team, make_tournament, db):
    m = _pending_match(db, make_user, make_team, make_tournament)
    u = make_user('bettor')
    u.coins = 1000
    db.session.commit()

    r = client.post('/api/v1/predict/vote',
                    json={'uid': u.id, 'match_id': m.id, 'vote_for': 1, 'bet_amount': 100})
    j = r.get_json()
    assert j['status'] == 'success'
    assert j['new_coins'] == 900

    from app.models import MatchVote
    assert MatchVote.query.filter_by(match_id=m.id, user_id=u.id).count() == 1


def test_vote_double_rejected(client, make_user, make_team, make_tournament, db):
    m = _pending_match(db, make_user, make_team, make_tournament)
    u = make_user('u')
    u.coins = 1000
    db.session.commit()
    client.post('/api/v1/predict/vote', json={'uid': u.id, 'match_id': m.id, 'vote_for': 1, 'bet_amount': 0})
    r = client.post('/api/v1/predict/vote', json={'uid': u.id, 'match_id': m.id, 'vote_for': 2, 'bet_amount': 0})
    assert r.status_code == 400


def test_vote_insufficient_funds(client, make_user, make_team, make_tournament, db):
    m = _pending_match(db, make_user, make_team, make_tournament)
    u = make_user('u')
    u.coins = 10
    db.session.commit()
    r = client.post('/api/v1/predict/vote', json={'uid': u.id, 'match_id': m.id, 'vote_for': 1, 'bet_amount': 100})
    assert r.status_code == 400


def test_vote_invalid_option(client, make_user, make_team, make_tournament, db):
    m = _pending_match(db, make_user, make_team, make_tournament)
    u = make_user('u')
    r = client.post('/api/v1/predict/vote', json={'uid': u.id, 'match_id': m.id, 'vote_for': 3, 'bet_amount': 0})
    assert r.status_code == 400


def test_vote_on_finished_match_rejected(client, make_user, make_team, make_tournament, db):
    m = _pending_match(db, make_user, make_team, make_tournament)
    m.status = 'finished'
    db.session.commit()
    u = make_user('u')
    r = client.post('/api/v1/predict/vote', json={'uid': u.id, 'match_id': m.id, 'vote_for': 1, 'bet_amount': 0})
    assert r.status_code == 400
