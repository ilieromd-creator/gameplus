"""Teste pentru magazin (/api/v1/shop/<uid>, /api/v1/shop/buy)."""


def _cheapest_item():
    from app.shop.routes import SHOP_ITEMS
    return min(SHOP_ITEMS, key=lambda i: i['price'])


def test_shop_get_structure(client, make_user):
    u = make_user('shopper')
    d = client.get(f'/api/v1/shop/{u.id}').get_json()['data']
    assert isinstance(d['items'], list) and len(d['items']) > 0
    assert d['purchased'] == []
    assert d['user_coins'] == (u.coins or 0)


def test_buy_insufficient_coins(client, make_user, db):
    u = make_user('poor')
    u.coins = 0
    db.session.commit()
    item = _cheapest_item()
    r = client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': item['id']})
    assert r.status_code == 400


def test_buy_success_deducts_and_owns(client, make_user, db):
    u = make_user('rich')
    item = _cheapest_item()
    u.coins = item['price'] + 100
    db.session.commit()

    r = client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': item['id']})
    j = r.get_json()
    assert j['status'] == 'success'
    assert j['new_coins'] == 100

    d = client.get(f'/api/v1/shop/{u.id}').get_json()['data']
    assert item['id'] in d['purchased']
    assert d['user_coins'] == 100


def test_buy_already_owned_rejected(client, make_user, db):
    u = make_user('owner')
    item = _cheapest_item()
    u.coins = item['price'] * 3
    db.session.commit()
    client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': item['id']})
    r = client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': item['id']})
    assert r.status_code == 400


def test_buy_unknown_item(client, make_user, db):
    u = make_user('u')
    u.coins = 99999
    db.session.commit()
    r = client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': 'item_inexistent_xyz'})
    assert r.status_code == 404
