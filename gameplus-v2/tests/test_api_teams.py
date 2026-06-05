"""Teste pentru endpoint-urile de management al echipelor (/api/v1/team/*)."""


def test_create_team(client, make_user):
    u = make_user('owner1')
    r = client.post('/api/v1/team/create',
                    json={'owner_id': u.id, 'name': 'Alpha', 'tag': 'ALP', 'game': 'cs2'})
    assert r.status_code == 200
    assert r.get_json()['status'] == 'success'


def test_create_team_duplicate_name(client, make_user, make_team):
    u = make_user('o')
    make_team(u, 'Alpha')
    r = client.post('/api/v1/team/create',
                    json={'owner_id': u.id, 'name': 'Alpha', 'tag': 'A2', 'game': 'cs2'})
    assert r.get_json()['status'] == 'error'


def test_create_team_missing_fields(client, make_user):
    u = make_user('o')
    r = client.post('/api/v1/team/create', json={'owner_id': u.id, 'name': 'X'})
    assert r.status_code == 400


def test_edit_team_wrong_owner_forbidden(client, make_user, make_team):
    owner = make_user('o')
    other = make_user('x')
    t = make_team(owner, 'Beta')
    r = client.post('/api/v1/team/edit',
                    json={'tid': t.id, 'owner_id': other.id, 'description': 'hack'})
    assert r.status_code == 403


def test_edit_team_updates_fields(client, make_user, make_team):
    owner = make_user('o')
    t = make_team(owner, 'BetaEdit')
    r = client.post('/api/v1/team/edit', json={
        'tid': t.id, 'owner_id': owner.id, 'description': 'Echipă tare',
        'country': 'MD', 'platforms': ['PC', 'PS5']
    })
    assert r.get_json()['status'] == 'success'


def test_change_role_then_remove(client, make_user, make_team, add_member):
    owner = make_user('o')
    member = make_user('m')
    t = make_team(owner, 'Gamma')
    add_member(t, member, role='Jucător')

    r = client.post('/api/v1/team/change-role',
                    json={'tid': t.id, 'user_id': member.id, 'role': 'Coach'})
    assert r.get_json()['status'] == 'success'

    r2 = client.post('/api/v1/team/remove-member',
                     json={'tid': t.id, 'user_id': member.id})
    assert r2.get_json()['status'] == 'success'


def test_change_role_invalid_role(client, make_user, make_team, add_member):
    owner = make_user('o')
    member = make_user('m')
    t = make_team(owner, 'GammaX')
    add_member(t, member)
    r = client.post('/api/v1/team/change-role',
                    json={'tid': t.id, 'user_id': member.id, 'role': 'Rege'})
    assert r.get_json()['status'] == 'error'


def test_cannot_remove_leader(client, make_user, make_team):
    owner = make_user('o')
    t = make_team(owner, 'Delta')
    r = client.post('/api/v1/team/remove-member',
                    json={'tid': t.id, 'user_id': owner.id})
    assert r.get_json()['status'] == 'error'


def test_invite_creates_pending(client, make_user, make_team):
    owner = make_user('o')
    make_user('inv')
    t = make_team(owner, 'Eps')
    r = client.post('/api/v1/team/invite', json={'tid': t.id, 'username': 'inv'})
    assert r.get_json()['status'] == 'success'


def test_invite_unknown_user(client, make_user, make_team):
    owner = make_user('o')
    t = make_team(owner, 'Eps2')
    r = client.post('/api/v1/team/invite', json={'tid': t.id, 'username': 'nimeni'})
    assert r.status_code == 404
