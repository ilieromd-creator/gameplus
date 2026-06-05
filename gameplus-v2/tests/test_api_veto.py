"""
Teste pentru veto-ul de hărți (/api/v1/match/<id>/veto*).
Acoperă mașina de stări Bo3: ban-ban-pick-pick-ban-ban -> decider.
"""

POOL = 'Mirage,Inferno,Nuke,Overpass,Ancient,Anubis,Vertigo'


def _setup(make_user, make_team, make_tournament, make_match):
    cap_a = make_user('capA')
    cap_b = make_user('capB')
    team_a = make_team(cap_a, 'TA', game='cs2')   # owner = leader => căpitan
    team_b = make_team(cap_b, 'TB', game='cs2')
    tour = make_tournament(cap_a, game='cs2', map_pool=POOL, best_of=3)
    match = make_match(tour, team_a, team_b)
    return cap_a, cap_b, team_a, team_b, match


def test_veto_initial_state(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    d = client.get(f'/api/v1/match/{match.id}/veto?uid={cap_a.id}').get_json()['data']
    assert d['current_action'] == 'ban'
    assert d['current_team_id'] == team_a.id
    assert d['is_captain'] is True
    assert d['my_team_id'] == team_a.id
    assert len(d['available']) == 7
    assert d['complete'] is False


def test_veto_no_map_pool_returns_error(client, make_user, make_team, make_tournament, make_match):
    cap_a = make_user('a')
    cap_b = make_user('b')
    ta = make_team(cap_a, 'TA')
    tb = make_team(cap_b, 'TB')
    tour = make_tournament(cap_a, game='cs2', map_pool='')  # fără map pool
    match = make_match(tour, ta, tb)
    r = client.get(f'/api/v1/match/{match.id}/veto?uid={cap_a.id}')
    assert r.status_code == 400


def test_veto_non_captain_rejected(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    stranger = make_user('rando')
    r = client.post(f'/api/v1/match/{match.id}/veto/action',
                    json={'uid': stranger.id, 'map_name': 'Mirage'})
    assert r.status_code == 403


def test_veto_wrong_turn_rejected(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    # E rândul lui A; B încearcă să acționeze
    r = client.post(f'/api/v1/match/{match.id}/veto/action',
                    json={'uid': cap_b.id, 'map_name': 'Mirage'})
    assert r.status_code == 403


def test_veto_unavailable_map_rejected(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    r = client.post(f'/api/v1/match/{match.id}/veto/action',
                    json={'uid': cap_a.id, 'map_name': 'HartaInexistenta'})
    assert r.status_code == 400


def test_veto_full_sequence_completes_with_decider(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    # ban(A), ban(B), pick(A), pick(B), ban(A), ban(B) -> rămâne Vertigo = decider
    actors = [cap_a, cap_b, cap_a, cap_b, cap_a, cap_b]
    maps = ['Mirage', 'Inferno', 'Nuke', 'Overpass', 'Ancient', 'Anubis']
    for actor, mp in zip(actors, maps):
        r = client.post(f'/api/v1/match/{match.id}/veto/action',
                        json={'uid': actor.id, 'map_name': mp})
        assert r.status_code == 200, r.get_json()

    d = client.get(f'/api/v1/match/{match.id}/veto?uid={cap_a.id}').get_json()['data']
    assert d['complete'] is True
    # 2 pick-uri + 1 decider
    assert len(d['selected_maps']) == 3
    assert 'Vertigo' in d['selected_maps']        # singura hartă rămasă = decider
    assert 'Nuke' in d['selected_maps']           # pick A
    assert 'Overpass' in d['selected_maps']       # pick B


def test_veto_action_after_complete_rejected(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    actors = [cap_a, cap_b, cap_a, cap_b, cap_a, cap_b]
    maps = ['Mirage', 'Inferno', 'Nuke', 'Overpass', 'Ancient', 'Anubis']
    for actor, mp in zip(actors, maps):
        client.post(f'/api/v1/match/{match.id}/veto/action',
                    json={'uid': actor.id, 'map_name': mp})
    # veto complet -> orice acțiune nouă e respinsă
    r = client.post(f'/api/v1/match/{match.id}/veto/action',
                    json={'uid': cap_a.id, 'map_name': 'Vertigo'})
    assert r.status_code == 400


def test_veto_timeout_auto_bans_first_available(client, make_user, make_team, make_tournament, make_match):
    cap_a, cap_b, team_a, team_b, match = _setup(make_user, make_team, make_tournament, make_match)
    before = client.get(f'/api/v1/match/{match.id}/veto?uid={cap_a.id}').get_json()['data']
    first_available = before['available'][0]

    r = client.post(f'/api/v1/match/{match.id}/veto/timeout', json={'uid': cap_a.id})
    assert r.status_code == 200
    after = r.get_json()['data']

    assert first_available not in after['available']
    assert len(after['steps']) == 1
    # după primul ban e rândul echipei B
    assert after['current_team_id'] == team_b.id
