"""
Catalog comun pentru emoji & stickere de chat (folosit de web + API mobil).
Fără importuri Flask/SQLAlchemy (ca games_config) ca să evite importuri circulare.

Stickerele sunt reprezentate ca emoji mari (fără găzduire de imagini), trimise în
mesaj ca textul `[sticker:<cod>]` și randate mare pe ambele platforme.
"""

# Emoji disponibile gratuit pentru toți (chat-ul nu e gol fără cumpărături)
BASE_EMOJIS = ['👍', '😂', '❤️', '🔥', '👏', '🎮', '😎', '💀']

EMOJI_PACKS = {
    'emoji_gaming': {
        'name': 'Pachet Emoji Gaming',
        'price': 300,
        'emojis': ['🎮', '🕹️', '👾', '🏆', '🎯', '🥇', '🛡️', '⚔️', '💥', '⚡'],
    },
    'emoji_reactions': {
        'name': 'Pachet Emoji Reacții',
        'price': 200,
        'emojis': ['😂', '😎', '😭', '🤯', '🙌', '💯', '🤝', '🫡', '🥶', '🤔'],
    },
    'emoji_meme': {
        'name': 'Pachet Emoji Meme',
        'price': 400,
        'emojis': ['🗿', '🤡', '😳', '🤓', '🫠', '😤', '🥲', '👀', '💅', '🫶'],
    },
}

STICKER_PACKS = {
    'sticker_hype': {
        'name': 'Stickere Hype',
        'price': 500,
        'stickers': [
            {'code': 'gg', 'emoji': '🏆'},
            {'code': 'clutch', 'emoji': '🔥'},
            {'code': 'ez', 'emoji': '😎'},
            {'code': 'rip', 'emoji': '💀'},
            {'code': 'pog', 'emoji': '🤯'},
            {'code': 'gigachad', 'emoji': '🗿'},
        ],
    },
    'sticker_emotes': {
        'name': 'Stickere Emotes',
        'price': 600,
        'stickers': [
            {'code': 'love', 'emoji': '❤️'},
            {'code': 'cry', 'emoji': '😭'},
            {'code': 'laugh', 'emoji': '😂'},
            {'code': 'salute', 'emoji': '🫡'},
            {'code': 'rage', 'emoji': '😤'},
            {'code': 'clap', 'emoji': '👏'},
        ],
    },
}

# Map global cod-sticker -> emoji (pentru randare pe ambele platforme)
STICKER_MAP = {}
for _pid, _p in STICKER_PACKS.items():
    for _s in _p['stickers']:
        STICKER_MAP[_s['code']] = _s['emoji']


def shop_entries():
    """Generează intrările de shop pentru pachetele de emoji & stickere."""
    entries = []
    for pid, p in EMOJI_PACKS.items():
        entries.append({
            'id': pid,
            'name': p['name'],
            'description': f"Deblochează {len(p['emojis'])} emoji noi în chat: {''.join(p['emojis'][:5])}…",
            'price': p['price'],
            'icon': 'fa-solid fa-face-smile',
            'color': '#f5c518',
            'type': 'emoji_pack',
            'value': pid,
        })
    for pid, p in STICKER_PACKS.items():
        entries.append({
            'id': pid,
            'name': p['name'],
            'description': f"Deblochează {len(p['stickers'])} stickere de chat: {''.join(s['emoji'] for s in p['stickers'][:5])}…",
            'price': p['price'],
            'icon': 'fa-solid fa-note-sticky',
            'color': '#b066ff',
            'type': 'sticker_pack',
            'value': pid,
        })
    return entries


def get_user_chat_assets(purchased_ids):
    """
    Întoarce emoji + stickere disponibile pentru un user, pe baza listei de
    iteme cumpărate (id-uri). Emoji-urile de bază sunt mereu incluse.
    """
    emojis = list(BASE_EMOJIS)
    stickers = []
    for pid in (purchased_ids or []):
        if pid in EMOJI_PACKS:
            for e in EMOJI_PACKS[pid]['emojis']:
                if e not in emojis:
                    emojis.append(e)
        elif pid in STICKER_PACKS:
            stickers.extend(STICKER_PACKS[pid]['stickers'])
    return {'emojis': emojis, 'stickers': stickers}


def render_sticker_text(message):
    """Pentru web: înlocuiește [sticker:cod] cu emoji-ul mare corespunzător."""
    import re
    def repl(m):
        return STICKER_MAP.get(m.group(1), '❓')
    return re.sub(r'\[sticker:([a-z0-9_]+)\]', repl, message or '')
