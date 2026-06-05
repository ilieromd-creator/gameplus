"""
Centralized game configuration — imported by multiple blueprints.
Keep this file free of Flask/SQLAlchemy imports to avoid circular imports.

Fiecare joc are 'starters' (titulari) și 'subs' (rezerve) — dimensiunea
roster-ului competitiv. Ex: CS2 = 5 titulari + 1 rezervă, PUBG = 4+2,
EA FC = 1+0 (1v1).
"""

GAMES = {
    'cs2':              {'name': 'CS2',               'color': '#f5a623', 'icon': 'fa-solid fa-crosshairs',      'desc': 'Counter-Strike 2',  'starters': 5, 'subs': 1},
    'valorant':         {'name': 'Valorant',           'color': '#ff4655', 'icon': 'fa-solid fa-bolt',            'desc': 'Valorant',          'starters': 5, 'subs': 1},
    'dota2':            {'name': 'Dota 2',             'color': '#c23c2a', 'icon': 'fa-solid fa-shield-halved',   'desc': 'Dota 2',            'starters': 5, 'subs': 1},
    'fc26':             {'name': 'EA FC 26',           'color': '#00a550', 'icon': 'fa-solid fa-futbol',          'desc': 'EA FC 26',          'starters': 1, 'subs': 0},
    'pubg':             {'name': 'PUBG',               'color': '#f5c518', 'icon': 'fa-solid fa-gun',             'desc': 'PUBG: Battlegrounds', 'starters': 4, 'subs': 2},
    'lol':              {'name': 'League of Legends',  'color': '#005a82', 'icon': 'fa-solid fa-dragon',          'desc': 'League of Legends', 'starters': 5, 'subs': 1},
    'apex':             {'name': 'Apex Legends',       'color': '#ff0000', 'icon': 'fa-solid fa-person-running',  'desc': 'Apex Legends',      'starters': 3, 'subs': 1},
    'fortnite':         {'name': 'Fortnite',           'color': '#00a2ff', 'icon': 'fa-brands fa-fort-awesome',   'desc': 'Fortnite',          'starters': 1, 'subs': 0},
    'efootball':        {'name': 'eFootball',          'color': '#112255', 'icon': 'fa-solid fa-futbol',          'desc': 'eFootball',         'starters': 1, 'subs': 0},
    'efootball_mobile': {'name': 'eFootball Mobile',   'color': '#112255', 'icon': 'fa-solid fa-mobile-screen',   'desc': 'eFootball Mobile',  'starters': 1, 'subs': 0},
    'pubg_mobile':      {'name': 'PUBG Mobile',        'color': '#f5c518', 'icon': 'fa-solid fa-mobile-screen',   'desc': 'PUBG Mobile',       'starters': 4, 'subs': 2},
    'clash_royale':     {'name': 'Clash Royale',       'color': '#5588ff', 'icon': 'fa-solid fa-crown',           'desc': 'Clash Royale',      'starters': 1, 'subs': 0},
    'rocket_league':    {'name': 'Rocket League',      'color': '#00a2ff', 'icon': 'fa-solid fa-car',             'desc': 'Rocket League',     'starters': 3, 'subs': 1},
    'brawl_stars':      {'name': 'Brawl Stars',        'color': '#ffcc00', 'icon': 'fa-solid fa-star',            'desc': 'Brawl Stars',       'starters': 3, 'subs': 2},
}


def get_roster_limits(game_key):
    """
    Întoarce (starters, subs) pentru un joc. Fallback (5, 1) dacă jocul
    nu e găsit sau nu are roster definit.
    """
    game = GAMES.get(game_key, {})
    return (game.get('starters', 5), game.get('subs', 1))
