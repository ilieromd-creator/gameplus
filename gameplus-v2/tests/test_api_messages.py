"""Teste pentru mesaje directe (/api/v1/messages/send, /messages/<uid>/<fid>)."""


def test_send_message_success(client, make_user):
    a = make_user('a')
    b = make_user('b')
    r = client.post('/api/v1/messages/send',
                    json={'sender_id': a.id, 'receiver_id': b.id, 'message': 'Salut'})
    j = r.get_json()
    assert r.status_code == 200
    assert j['status'] == 'success'
    assert j['data']['message'] == 'Salut'
    assert j['data']['sender_id'] == a.id
    assert j['data']['receiver_id'] == b.id
    assert 'id' in j['data'] and 'created_at' in j['data']


def test_send_message_missing_fields(client, make_user):
    a = make_user('a')
    r = client.post('/api/v1/messages/send', json={'sender_id': a.id})
    assert r.status_code == 400


def test_send_empty_message_rejected(client, make_user):
    a = make_user('a')
    b = make_user('b')
    r = client.post('/api/v1/messages/send',
                    json={'sender_id': a.id, 'receiver_id': b.id, 'message': '   '})
    assert r.status_code == 400


def test_send_to_unknown_user(client, make_user):
    a = make_user('a')
    r = client.post('/api/v1/messages/send',
                    json={'sender_id': a.id, 'receiver_id': 99999, 'message': 'hei'})
    assert r.status_code == 404


def test_get_conversation_ordered_and_friend_info(client, make_user):
    a = make_user('a')
    b = make_user('b')
    client.post('/api/v1/messages/send', json={'sender_id': a.id, 'receiver_id': b.id, 'message': 'unu'})
    client.post('/api/v1/messages/send', json={'sender_id': b.id, 'receiver_id': a.id, 'message': 'doi'})

    res = client.get(f'/api/v1/messages/{a.id}/{b.id}').get_json()
    assert res['status'] == 'success'
    assert res['friend']['id'] == b.id
    assert [m['message'] for m in res['data']] == ['unu', 'doi']


def test_get_conversation_marks_received_read(client, make_user, db):
    a = make_user('a')
    b = make_user('b')
    client.post('/api/v1/messages/send', json={'sender_id': b.id, 'receiver_id': a.id, 'message': 'necitit'})

    from app.models import DirectMessage
    before = DirectMessage.query.filter_by(receiver_id=a.id, is_read=False).count()
    assert before == 1

    client.get(f'/api/v1/messages/{a.id}/{b.id}')  # a deschide conversația
    after = DirectMessage.query.filter_by(receiver_id=a.id, is_read=False).count()
    assert after == 0


def test_conversations_empty(client, make_user):
    u = make_user('lonely')
    d = client.get(f'/api/v1/conversations/{u.id}').get_json()['data']
    assert d == []


def test_conversations_lists_partner_with_last_message(client, make_user):
    a = make_user('a')
    b = make_user('b')
    client.post('/api/v1/messages/send', json={'sender_id': a.id, 'receiver_id': b.id, 'message': 'hei'})
    client.post('/api/v1/messages/send', json={'sender_id': b.id, 'receiver_id': a.id, 'message': 'salut inapoi'})

    d = client.get(f'/api/v1/conversations/{a.id}').get_json()['data']
    assert len(d) == 1
    c = d[0]
    assert c['friend_id'] == b.id
    assert c['username'] == 'b'
    assert c['last_message'] == 'salut inapoi'
    assert c['last_from_me'] is False


def test_conversations_unread_count(client, make_user):
    a = make_user('a')
    b = make_user('b')
    # b îi trimite lui a 2 mesaje necitite
    client.post('/api/v1/messages/send', json={'sender_id': b.id, 'receiver_id': a.id, 'message': 'unu'})
    client.post('/api/v1/messages/send', json={'sender_id': b.id, 'receiver_id': a.id, 'message': 'doi'})

    d = client.get(f'/api/v1/conversations/{a.id}').get_json()['data']
    assert d[0]['unread'] == 2

    # după ce a deschide conversația, unread devine 0
    client.get(f'/api/v1/messages/{a.id}/{b.id}')
    d2 = client.get(f'/api/v1/conversations/{a.id}').get_json()['data']
    assert d2[0]['unread'] == 0
