"""Teste pentru endpoint-urile info: /v1/games, /v1/stats, /v1/platform-info."""


def test_games_list(client):
    d = client.get('/api/v1/games').get_json()['data']
    assert len(d) > 0
    g = d[0]
    for key in ('id', 'name', 'color', 'icon', 'teams', 'tournaments'):
        assert key in g
    # icon e mapat la FA5 (fără prefix fa-solid)
    assert ' ' not in g['icon']


def test_games_team_counts(client, make_user, make_team):
    u = make_user('o')
    make_team(u, 'CS Team', game='cs2')
    d = client.get('/api/v1/games').get_json()['data']
    cs2 = next(g for g in d if g['id'] == 'cs2')
    assert cs2['teams'] >= 1


def test_platform_stats(client, make_user, make_team):
    a = make_user('a')
    make_team(a, 'T1')
    d = client.get('/api/v1/stats').get_json()['data']
    assert d['users'] >= 1
    assert d['teams'] >= 1
    assert 'tournaments' in d and 'matches' in d


def test_platform_info_structure(client, make_user):
    make_user('champ')
    d = client.get('/api/v1/platform-info').get_json()['data']
    assert 'sponsors' in d
    assert isinstance(d['hall_of_fame'], list)
    assert isinstance(d['activities'], list)
