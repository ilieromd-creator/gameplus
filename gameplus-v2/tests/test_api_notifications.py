"""Teste pentru centrul de notificări (/api/v1/notifications*, respond)."""


def test_notifications_empty_structure(client, make_user):
    u = make_user('n')
    d = client.get(f'/api/v1/notifications/{u.id}').get_json()['data']
    for key in ('notifications', 'friend_requests', 'team_invites', 'challenges'):
        assert key in d and isinstance(d[key], list)
    assert d['unread'] == 0


def test_friend_request_listed_and_accept(client, make_user, db):
    a = make_user('requester')
    b = make_user('receiver')
    from app.models import Friendship
    fr = Friendship(user_id=a.id, friend_id=b.id, status='pending')
    db.session.add(fr)
    db.session.commit()

    d = client.get(f'/api/v1/notifications/{b.id}').get_json()['data']
    assert len(d['friend_requests']) == 1
    assert d['friend_requests'][0]['username'] == 'requester'
    rid = d['friend_requests'][0]['id']

    r = client.post('/api/v1/friend_requests/respond',
                    json={'request_id': rid, 'action': 'accept', 'uid': b.id})
    assert r.get_json()['status'] == 'success'

    from app.models import Friendship as F
    assert F.query.get(rid).status == 'accepted'


def test_friend_request_decline_deletes(client, make_user, db):
    a = make_user('a')
    b = make_user('b')
    from app.models import Friendship
    fr = Friendship(user_id=a.id, friend_id=b.id, status='pending')
    db.session.add(fr)
    db.session.commit()
    rid = fr.id

    r = client.post('/api/v1/friend_requests/respond',
                    json={'request_id': rid, 'action': 'decline', 'uid': b.id})
    assert r.get_json()['status'] == 'success'
    from app.models import Friendship as F
    assert F.query.get(rid) is None


def test_friend_request_wrong_user_forbidden(client, make_user, db):
    a = make_user('a')
    b = make_user('b')
    intruder = make_user('intrus')
    from app.models import Friendship
    fr = Friendship(user_id=a.id, friend_id=b.id, status='pending')
    db.session.add(fr)
    db.session.commit()
    r = client.post('/api/v1/friend_requests/respond',
                    json={'request_id': fr.id, 'action': 'accept', 'uid': intruder.id})
    assert r.status_code == 403


def test_team_invite_listed_and_accept_adds_member(client, make_user, make_team, db):
    owner = make_user('owner')
    invitee = make_user('invitee')
    team = make_team(owner, 'InviteTeam', game='cs2')
    from app.models import TeamInvite, TeamMember
    inv = TeamInvite(team_id=team.id, user_id=invitee.id, status='pending', type='invite')
    db.session.add(inv)
    db.session.commit()

    d = client.get(f'/api/v1/notifications/{invitee.id}').get_json()['data']
    assert len(d['team_invites']) == 1
    assert d['team_invites'][0]['team_name'] == 'InviteTeam'
    iid = d['team_invites'][0]['id']

    r = client.post('/api/v1/team_invites/respond',
                    json={'invite_id': iid, 'action': 'accept', 'uid': invitee.id})
    assert r.get_json()['status'] == 'success'
    assert TeamMember.query.filter_by(team_id=team.id, user_id=invitee.id).first() is not None


def test_mark_all_read_clears_unread(client, make_user, db):
    u = make_user('u')
    from app.models import Notification
    db.session.add(Notification(user_id=u.id, title='Salut', message='Test', type='info'))
    db.session.commit()

    assert client.get(f'/api/v1/notifications/{u.id}').get_json()['data']['unread'] == 1
    client.post('/api/v1/notifications/read', json={'uid': u.id})
    assert client.get(f'/api/v1/notifications/{u.id}').get_json()['data']['unread'] == 0
