"""Teste pentru emoji & stickere de chat (shop packs + /v1/chat/assets)."""


def test_packs_appear_in_shop(client, make_user):
    u = make_user('u')
    items = client.get(f'/api/v1/shop/{u.id}').get_json()['data']['items']
    types = {i['type'] for i in items}
    assert 'emoji_pack' in types
    assert 'sticker_pack' in types


def test_base_assets_without_purchase(client, make_user):
    u = make_user('u')
    d = client.get(f'/api/v1/chat/assets/{u.id}').get_json()['data']
    assert len(d['emojis']) >= 1   # emoji de bază mereu disponibile
    assert d['stickers'] == []
    assert isinstance(d['sticker_map'], dict)


def test_buy_emoji_pack_unlocks_emojis(client, make_user, db):
    u = make_user('u')
    u.coins = 5000
    db.session.commit()
    base = len(client.get(f'/api/v1/chat/assets/{u.id}').get_json()['data']['emojis'])

    r = client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': 'emoji_gaming'})
    assert r.get_json()['status'] == 'success'

    after = client.get(f'/api/v1/chat/assets/{u.id}').get_json()['data']['emojis']
    assert len(after) > base


def test_buy_sticker_pack_unlocks_stickers(client, make_user, db):
    u = make_user('u')
    u.coins = 5000
    db.session.commit()

    r = client.post('/api/v1/shop/buy', json={'uid': u.id, 'item_id': 'sticker_hype'})
    assert r.get_json()['status'] == 'success'

    d = client.get(f'/api/v1/chat/assets/{u.id}').get_json()['data']
    assert len(d['stickers']) >= 1
    codes = {s['code'] for s in d['stickers']}
    assert 'gg' in codes
    assert d['sticker_map']['gg']  # are emoji mapat
