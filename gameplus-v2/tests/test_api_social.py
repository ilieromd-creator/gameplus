"""Teste pentru Social: căutare utilizatori + cereri de prietenie."""


def test_search_requires_min_length(client, make_user):
    me = make_user('me')
    make_user('alexandru')
    d = client.get(f'/api/v1/users/search?q=a&uid={me.id}').get_json()['data']
    assert d == []  # sub 2 caractere


def test_search_finds_and_excludes_self(client, make_user):
    me = make_user('mihai')
    make_user('mircea')
    d = client.get(f'/api/v1/users/search?q=mi&uid={me.id}').get_json()['data']
    names = [u['username'] for u in d]
    assert 'mircea' in names
    assert 'mihai' not in names  # nu te include pe tine
    assert all(u['relation'] == 'none' for u in d)


def test_add_friend_creates_pending_and_relation(client, make_user):
    a = make_user('aaa')
    b = make_user('bbb')

    r = client.post('/api/v1/friends/add', json={'uid': a.id, 'target_id': b.id})
    assert r.get_json()['status'] == 'success'

    # A vede relația ca 'pending_sent'
    da = client.get(f'/api/v1/users/search?q=bbb&uid={a.id}').get_json()['data']
    assert da[0]['relation'] == 'pending_sent'

    # B vede relația ca 'pending_received'
    db_ = client.get(f'/api/v1/users/search?q=aaa&uid={b.id}').get_json()['data']
    assert db_[0]['relation'] == 'pending_received'


def test_add_friend_self_rejected(client, make_user):
    a = make_user('solo')
    r = client.post('/api/v1/friends/add', json={'uid': a.id, 'target_id': a.id})
    assert r.status_code == 400


def test_add_friend_duplicate_rejected(client, make_user):
    a = make_user('a')
    b = make_user('b')
    client.post('/api/v1/friends/add', json={'uid': a.id, 'target_id': b.id})
    r = client.post('/api/v1/friends/add', json={'uid': a.id, 'target_id': b.id})
    assert r.status_code == 400


def test_add_friend_already_friends_rejected(client, make_user, db):
    a = make_user('a')
    b = make_user('b')
    from app.models import Friendship
    db.session.add(Friendship(user_id=a.id, friend_id=b.id, status='accepted'))
    db.session.commit()
    r = client.post('/api/v1/friends/add', json={'uid': b.id, 'target_id': a.id})
    assert r.status_code == 400
