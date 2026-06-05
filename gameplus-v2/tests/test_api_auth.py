"""Teste pentru login & register mobil (/api/v1/login, /api/v1/register)."""


def _register(client, username='player1', email='player1@test.com', password='parola123'):
    return client.post('/api/v1/register',
                       json={'username': username, 'email': email, 'password': password})


# ─── REGISTER ─────────────────────────────────────────────

def test_register_success(client):
    r = _register(client)
    j = r.get_json()
    assert r.status_code == 200
    assert j['status'] == 'success'
    assert j['user']['id'] > 0
    assert j['user']['username'] == 'player1'


def test_register_short_password_rejected(client):
    r = _register(client, password='123')
    assert r.status_code == 400
    assert r.get_json()['status'] == 'error'


def test_register_invalid_email_rejected(client):
    r = _register(client, email='nu-e-email')
    assert r.status_code == 400


def test_register_short_username_rejected(client):
    r = _register(client, username='ab')
    assert r.status_code == 400


def test_register_duplicate_username_case_insensitive(client):
    _register(client, username='Gamer', email='a@test.com')
    r = _register(client, username='gamer', email='b@test.com')
    assert r.status_code == 400
    assert 'utilizator' in r.get_json()['message'].lower()


def test_register_duplicate_email_case_insensitive(client):
    _register(client, username='u1', email='Dup@Test.com')
    r = _register(client, username='u2', email='dup@test.com')
    assert r.status_code == 400
    assert 'email' in r.get_json()['message'].lower()


def test_register_normalizes_email_lowercase(client):
    r = _register(client, username='u1', email='MiXeD@Test.COM')
    assert r.get_json()['user']['email'] == 'mixed@test.com'


# ─── LOGIN ────────────────────────────────────────────────

def test_login_by_email_case_insensitive(client):
    _register(client, username='loginuser', email='login@test.com', password='parola123')
    r = client.post('/api/v1/login', json={'email': 'LOGIN@test.com', 'password': 'parola123'})
    assert r.status_code == 200
    assert r.get_json()['user']['username'] == 'loginuser'


def test_login_by_username(client):
    _register(client, username='byname', email='byname@test.com', password='parola123')
    r = client.post('/api/v1/login', json={'email': 'byname', 'password': 'parola123'})
    assert r.status_code == 200
    assert r.get_json()['status'] == 'success'


def test_login_wrong_password(client):
    _register(client, username='u', email='u@test.com', password='parola123')
    r = client.post('/api/v1/login', json={'email': 'u@test.com', 'password': 'gresit'})
    assert r.status_code == 401
    assert r.get_json()['status'] == 'error'


def test_login_missing_fields(client):
    r = client.post('/api/v1/login', json={'email': 'x@test.com'})
    assert r.status_code == 400


def test_login_trims_whitespace(client):
    _register(client, username='trimuser', email='trim@test.com', password='parola123')
    r = client.post('/api/v1/login', json={'email': '  trim@test.com  ', 'password': 'parola123'})
    assert r.status_code == 200
