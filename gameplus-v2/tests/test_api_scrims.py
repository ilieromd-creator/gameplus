"""Teste pentru endpoint-urile de scrims (/api/v1/scrims*)."""


def _create_scrim(client, owner, team, game='cs2', rank='Orice nivel'):
    return client.post('/api/v1/scrims/create',
                       json={'owner_id': owner.id, 'team_id': team.id, 'game': game, 'rank_level': rank})


def test_create_and_list_scrim(client, make_user, make_team):
    u = make_user('o')
    t = make_team(u, 'T1', game='cs2')
    r = _create_scrim(client, u, t, rank='Pro')
    assert r.get_json()['status'] == 'success'

    lst = client.get('/api/v1/scrims').get_json()['data']
    assert len(lst) == 1
    assert lst[0]['team_id'] == t.id
    assert lst[0]['rank_level'] == 'Pro'
    assert lst[0]['status'] == 'open'


def test_create_scrim_wrong_owner(client, make_user, make_team):
    owner = make_user('o')
    other = make_user('x')
    t = make_team(owner, 'T1')
    r = _create_scrim(client, other, t)
    assert r.status_code == 403


def test_accept_scrim_closes_it(client, make_user, make_team):
    a = make_user('a')
    b = make_user('b')
    ta = make_team(a, 'TA')
    tb = make_team(b, 'TB')
    sid = _create_scrim(client, a, ta).get_json()['scrim_id']

    r = client.post(f'/api/v1/scrims/{sid}/accept',
                    json={'owner_id': b.id, 'my_team_id': tb.id})
    assert r.get_json()['status'] == 'success'

    # Nu mai apare în lista de scrim-uri deschise
    assert client.get('/api/v1/scrims').get_json()['data'] == []


def test_cannot_accept_with_posting_team(client, make_user, make_team):
    a = make_user('a')
    ta = make_team(a, 'TA')
    sid = _create_scrim(client, a, ta).get_json()['scrim_id']
    r = client.post(f'/api/v1/scrims/{sid}/accept',
                    json={'owner_id': a.id, 'my_team_id': ta.id})
    assert r.get_json()['status'] == 'error'


def test_accept_with_team_not_owned(client, make_user, make_team):
    a = make_user('a')
    b = make_user('b')
    ta = make_team(a, 'TA')
    tb = make_team(b, 'TB')
    sid = _create_scrim(client, a, ta).get_json()['scrim_id']
    # b încearcă să accepte cu echipa lui a (pe care nu o deține)
    r = client.post(f'/api/v1/scrims/{sid}/accept',
                    json={'owner_id': b.id, 'my_team_id': ta.id})
    assert r.status_code == 403


def test_cancel_scrim(client, make_user, make_team):
    a = make_user('a')
    ta = make_team(a, 'TA')
    sid = _create_scrim(client, a, ta).get_json()['scrim_id']
    r = client.post(f'/api/v1/scrims/{sid}/cancel', json={'owner_id': a.id})
    assert r.get_json()['status'] == 'success'
    assert client.get('/api/v1/scrims').get_json()['data'] == []


def test_cancel_scrim_wrong_owner(client, make_user, make_team):
    a = make_user('a')
    other = make_user('x')
    ta = make_team(a, 'TA')
    sid = _create_scrim(client, a, ta).get_json()['scrim_id']
    r = client.post(f'/api/v1/scrims/{sid}/cancel', json={'owner_id': other.id})
    assert r.status_code == 403


def test_owned_teams_endpoint(client, make_user, make_team):
    u = make_user('o')
    make_team(u, 'T1')
    make_team(u, 'T2')
    d = client.get(f'/api/v1/user/{u.id}/owned-teams').get_json()['data']
    assert len(d) == 2
    assert {'T1', 'T2'} == {t['name'] for t in d}
