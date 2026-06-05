"""Teste pentru endpoint-urile de organizații (/api/v1/org*, /api/v1/orgs)."""


def _create_org(client, owner, name='Nova', description='desc'):
    r = client.post('/api/v1/org/create',
                    json={'owner_id': owner.id, 'name': name, 'description': description})
    return r


def test_create_and_get_org(client, make_user):
    u = make_user('o')
    r = _create_org(client, u, 'Nova')
    j = r.get_json()
    assert j['status'] == 'success'
    oid = j['org_id']

    d = client.get(f'/api/v1/org/{oid}?viewer={u.id}').get_json()['data']
    assert d['name'] == 'Nova'
    assert d['owner_id'] == u.id
    assert d['teams'] == []
    assert d['members'] == []


def test_create_org_duplicate_name(client, make_user):
    u = make_user('o')
    _create_org(client, u, 'Dup')
    r = _create_org(client, u, 'Dup')
    assert r.get_json()['status'] == 'error'


def test_orgs_list(client, make_user):
    u = make_user('o')
    _create_org(client, u, 'A1')
    _create_org(client, u, 'A2')
    data = client.get('/api/v1/orgs').get_json()['data']
    assert len(data) == 2
    assert {'A1', 'A2'} == {o['name'] for o in data}


def test_add_team_to_org(client, make_user, make_team):
    u = make_user('o')
    t = make_team(u, 'T1')
    oid = _create_org(client, u, 'Org').get_json()['org_id']

    r = client.post('/api/v1/org/add-team',
                    json={'oid': oid, 'owner_id': u.id, 'team_id': t.id})
    assert r.get_json()['status'] == 'success'

    d = client.get(f'/api/v1/org/{oid}').get_json()['data']
    assert any(x['id'] == t.id for x in d['teams'])


def test_add_team_wrong_owner_forbidden(client, make_user, make_team):
    owner = make_user('o')
    other = make_user('x')
    t = make_team(owner, 'T1')
    oid = _create_org(client, owner, 'Org').get_json()['org_id']
    r = client.post('/api/v1/org/add-team',
                    json={'oid': oid, 'owner_id': other.id, 'team_id': t.id})
    assert r.status_code == 403


def test_add_and_remove_member(client, make_user):
    u = make_user('o')
    make_user('staff')
    oid = _create_org(client, u, 'Org').get_json()['org_id']

    r = client.post('/api/v1/org/add-member',
                    json={'oid': oid, 'owner_id': u.id, 'username': 'staff', 'role': 'Manager'})
    assert r.get_json()['status'] == 'success'

    d = client.get(f'/api/v1/org/{oid}').get_json()['data']
    assert len(d['members']) == 1
    member_row_id = d['members'][0]['id']
    assert d['members'][0]['role'] == 'Manager'

    r2 = client.post('/api/v1/org/remove-member',
                     json={'oid': oid, 'owner_id': u.id, 'member_id': member_row_id})
    assert r2.get_json()['status'] == 'success'

    d2 = client.get(f'/api/v1/org/{oid}').get_json()['data']
    assert d2['members'] == []


def test_add_member_unknown_user(client, make_user):
    u = make_user('o')
    oid = _create_org(client, u, 'Org').get_json()['org_id']
    r = client.post('/api/v1/org/add-member',
                    json={'oid': oid, 'owner_id': u.id, 'username': 'fantoma', 'role': 'Coach'})
    assert r.status_code == 404


def test_edit_org(client, make_user):
    u = make_user('o')
    oid = _create_org(client, u, 'Org').get_json()['org_id']
    r = client.post('/api/v1/org/edit', json={
        'oid': oid, 'owner_id': u.id, 'name': 'Org Nou',
        'description': 'x', 'social_instagram': '@org'
    })
    assert r.get_json()['status'] == 'success'
    d = client.get(f'/api/v1/org/{oid}').get_json()['data']
    assert d['name'] == 'Org Nou'
    assert d['social_instagram'] == '@org'


def test_org_unassigned_teams_for_viewer(client, make_user, make_team):
    u = make_user('o')
    make_team(u, 'Free1')
    oid = _create_org(client, u, 'Org').get_json()['org_id']
    d = client.get(f'/api/v1/org/{oid}?viewer={u.id}').get_json()['data']
    assert any(t['name'] == 'Free1' for t in d['my_unassigned_teams'])
