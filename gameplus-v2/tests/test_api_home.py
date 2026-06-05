"""Teste pentru endpoint-ul agregator Home (/api/v1/home/<uid>)."""


def test_home_returns_full_structure(client, make_user):
    u = make_user('homer')
    r = client.get(f'/api/v1/home/{u.id}')
    assert r.status_code == 200
    d = r.get_json()['data']
    assert d['user']['username'] == 'homer'
    assert d['user']['xp_for_next'] == (u.level or 1) * 500
    for key in ('live_matches', 'recent_matches', 'open_tournaments', 'top_players'):
        assert key in d and isinstance(d[key], list)
    assert isinstance(d['unread_notifications'], int)


def test_home_unknown_user_404(client):
    r = client.get('/api/v1/home/999999')
    assert r.status_code == 404


def test_home_open_tournaments_listed(client, make_user, make_tournament):
    u = make_user('o')
    t = make_tournament(u, game='cs2')  # status implicit = 'registration'
    d = client.get(f'/api/v1/home/{u.id}').get_json()['data']
    assert any(x['id'] == t.id for x in d['open_tournaments'])


def test_home_top_players_sorted_by_coins(client, make_user, db):
    a = make_user('rich')
    b = make_user('poor')
    a.coins = 5000
    b.coins = 10
    db.session.commit()
    d = client.get(f'/api/v1/home/{a.id}').get_json()['data']
    usernames = [p['username'] for p in d['top_players']]
    assert usernames.index('rich') < usernames.index('poor')


def test_home_win_rate_computed(client, make_user, db):
    u = make_user('winner')
    u.wins = 3
    u.losses = 1
    db.session.commit()
    d = client.get(f'/api/v1/home/{u.id}').get_json()['data']
    assert d['user']['matches_played'] == 4
    assert d['user']['win_rate'] == 75
