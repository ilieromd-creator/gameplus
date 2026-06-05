from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.shop import shop
import json

# Produse disponibile in versiunea Beta
SHOP_ITEMS = [
    {
        'id': 'badge_vip',
        'name': 'Insigna VIP',
        'description': 'Oferă o insignă exclusivă VIP 👑 lângă numele tău pe profil.',
        'price': 500,
        'icon': 'fa-crown',
        'color': '#ffcc00',
        'type': 'badge',
        'value': 'VIP'
    },
    {
        'id': 'badge_pro',
        'name': 'Insigna PRO',
        'description': 'Oferă o insignă PRO ⭐ pe profil, arată că joci la un alt nivel.',
        'price': 800,
        'icon': 'fa-star',
        'color': '#10b981',
        'type': 'badge',
        'value': 'PRO'
    },
    {
        'id': 'badge_founder',
        'name': 'Insigna Fondator',
        'description': 'O insignă de colecție 💎 pentru primii membri ai platformei.',
        'price': 5000,
        'icon': 'fa-gem',
        'color': '#ffffff',
        'type': 'badge',
        'value': 'Fondator'
    },
    {
        'id': 'badge_sponsor',
        'name': 'Insigna Sponsor',
        'description': 'Susține platforma! Insignă aurie exclusivă 🎗️.',
        'price': 3000,
        'icon': 'fa-ribbon',
        'color': '#ff7700',
        'type': 'badge',
        'value': 'Sponsor'
    },
    {
        'id': 'badge_champion',
        'name': 'Insigna Campion',
        'description': 'Dovedește-ți supremația cu insigna campionilor 🛡️.',
        'price': 2500,
        'icon': 'fa-shield',
        'color': '#ff0055',
        'type': 'badge',
        'value': 'Campion'
    },
    {
        'id': 'color_cyan',
        'name': 'Nume Neon Cyan',
        'description': 'Îți colorează numele de utilizator într-un cyan strălucitor pe tot site-ul.',
        'price': 1000,
        'icon': 'fa-palette',
        'color': '#00e5ff',
        'type': 'profile_color',
        'value': '#00e5ff'
    },
    {
        'id': 'color_ice',
        'name': 'Nume Ice Blue',
        'description': 'Un albastru glacial pentru jucătorii cu sânge rece.',
        'price': 1500,
        'icon': 'fa-snowflake',
        'color': '#00ccff',
        'type': 'profile_color',
        'value': '#00ccff'
    },
    {
        'id': 'color_pink',
        'name': 'Nume Neon Pink',
        'description': 'Roz electric vibrant care atrage toate privirile.',
        'price': 1500,
        'icon': 'fa-heart',
        'color': '#ff00aa',
        'type': 'profile_color',
        'value': '#ff00aa'
    },
    {
        'id': 'color_orange',
        'name': 'Nume Neon Orange',
        'description': 'Îți colorează numele de utilizator într-un portocaliu vibrant.',
        'price': 1000,
        'icon': 'fa-fire',
        'color': '#ff6400',
        'type': 'profile_color',
        'value': '#ff6400'
    },
    {
        'id': 'color_purple',
        'name': 'Nume Neon Purple',
        'description': 'Îți colorează numele de utilizator într-un mov legendar.',
        'price': 1000,
        'icon': 'fa-bolt',
        'color': '#b300ff',
        'type': 'profile_color',
        'value': '#b300ff'
    },
    {
        'id': 'color_green',
        'name': 'Nume Toxic Green',
        'description': 'Îți colorează numele de utilizator într-un verde toxic și agresiv.',
        'price': 1000,
        'icon': 'fa-biohazard',
        'color': '#00ff66',
        'type': 'profile_color',
        'value': '#00ff66'
    },
    {
        'id': 'color_red',
        'name': 'Nume Blood Red',
        'description': 'Îți colorează numele de utilizator într-un roșu intens și impunător.',
        'price': 1000,
        'icon': 'fa-droplet',
        'color': '#ff0055',
        'type': 'profile_color',
        'value': '#ff0055'
    },
    {
        'id': 'color_gold',
        'name': 'Nume Prestige Gold',
        'description': 'Îți colorează numele de utilizator în auriu premium. Pentru campioni.',
        'price': 2500,
        'icon': 'fa-trophy',
        'color': '#ffd700',
        'type': 'profile_color',
        'value': '#ffd700'
    },
    {
        'id': 'font_cyberpunk',
        'name': 'Nume Cyberpunk (Orbitron)',
        'description': 'Aplică fontul futurist Orbitron EXCLUSIV pe numele tău (în bară și profil).',
        'price': 2000,
        'icon': 'fa-microchip',
        'color': '#00e5ff',
        'type': 'profile_font',
        'value': 'Orbitron'
    },
    {
        'id': 'font_hacker',
        'name': 'Nume Hacker (Fira Code)',
        'description': 'Aplică fontul de terminal Fira Code EXCLUSIV pe numele tău.',
        'price': 1500,
        'icon': 'fa-terminal',
        'color': '#00ff66',
        'type': 'profile_font',
        'value': 'Fira Code'
    },
    {
        'id': 'font_esports',
        'name': 'Nume Esports (Teko)',
        'description': 'Aplică fontul pătrățos Teko EXCLUSIV pe numele tău.',
        'price': 1000,
        'icon': 'fa-gamepad',
        'color': '#ff0055',
        'type': 'profile_font',
        'value': 'Teko'
    },
    {
        'id': 'site_cyberpunk',
        'name': 'Site Cyberpunk',
        'description': 'Transformă TOT TEXTUL site-ului într-o experiență futuristă (Orbitron).',
        'price': 3000,
        'icon': 'fa-globe',
        'color': '#00e5ff',
        'type': 'site_font',
        'value': 'Orbitron'
    },
    {
        'id': 'site_hacker',
        'name': 'Site Hacker',
        'description': 'Transformă TOT TEXTUL site-ului într-un terminal de codare (Fira Code).',
        'price': 2500,
        'icon': 'fa-laptop-code',
        'color': '#00ff66',
        'type': 'site_font',
        'value': 'Fira Code'
    },
    {
        'id': 'site_esports',
        'name': 'Site Esports',
        'description': 'Transformă TOT TEXTUL site-ului într-un stil agresiv de competiție (Teko).',
        'price': 2000,
        'icon': 'fa-trophy',
        'color': '#ff0055',
        'type': 'site_font',
        'value': 'Teko'
    },
    {
        'id': 'anim_float',
        'name': 'Animație Float',
        'description': 'Avatarul tău va pluti ușor pe profil.',
        'price': 1500,
        'icon': 'fa-angles-up',
        'color': '#00e5ff',
        'type': 'profile_animation',
        'value': 'anim-float'
    },
    {
        'id': 'anim_pulse',
        'name': 'Animație Pulse',
        'description': 'O aură de energie pulsează în jurul avatarului tău.',
        'price': 2500,
        'icon': 'fa-heart-pulse',
        'color': '#ff0055',
        'type': 'profile_animation',
        'value': 'anim-pulse'
    },
    {
        'id': 'anim_hologram',
        'name': 'Hologramă Glitch',
        'description': 'Transformă-ți poza de profil într-o hologramă instabilă.',
        'price': 4000,
        'icon': 'fa-barcode',
        'color': '#00ff66',
        'type': 'profile_animation',
        'value': 'anim-hologram'
    },
    {
        'id': 'frame_neon',
        'name': 'Ramă Neon Cyan',
        'description': 'O bordură luminoasă cyber în jurul avatarului.',
        'price': 2000,
        'icon': 'fa-square',
        'color': '#00e5ff',
        'type': 'profile_frame',
        'value': 'frame-neon'
    },
    {
        'id': 'frame_gold',
        'name': 'Ramă Gold Prestige',
        'description': 'Ramă aurie strălucitoare rezervată campionilor.',
        'price': 5000,
        'icon': 'fa-medal',
        'color': '#ffcc00',
        'type': 'profile_frame',
        'value': 'frame-gold'
    },
    {
        'id': 'frame_crimson',
        'name': 'Ramă Crimson Fire',
        'description': 'O ramă roșiatică intensă cu umbre sângerii.',
        'price': 3000,
        'icon': 'fa-fire',
        'color': '#ef4444',
        'type': 'profile_frame',
        'value': 'frame-crimson'
    },
    {
        'id': 'banner_matrix',
        'name': 'Banner Matrix',
        'description': 'Ploaie de cod Matrix pe fundalul profilului tău.',
        'price': 4500,
        'icon': 'fa-binary',
        'color': '#00ff66',
        'type': 'profile_banner_style',
        'value': 'banner-matrix'
    },
    {
        'id': 'banner_cyber',
        'name': 'Banner Cyber Grid',
        'description': 'Grid animat retro-wave în header-ul profilului.',
        'price': 5500,
        'icon': 'fa-border-all',
        'color': '#ff00ff',
        'type': 'profile_banner_style',
        'value': 'banner-cyber'
    },
    {
        'id': 'banner_lightning',
        'name': 'Banner Furtună',
        'description': 'Fulgere care lovesc dinamic banner-ul tău.',
        'price': 6000,
        'icon': 'fa-bolt',
        'color': '#00e5ff',
        'type': 'profile_banner_style',
        'value': 'banner-lightning'
    },
    {
        'id': 'banner_fire',
        'name': 'Banner Foc Infernal',
        'description': 'Flăcări animate intense la baza bannerului tău.',
        'price': 6500,
        'icon': 'fa-fire-flame-curved',
        'color': '#ff3300',
        'type': 'profile_banner_style',
        'value': 'banner-fire'
    },
    {
        'id': 'banner_stars',
        'name': 'Banner Galaxie',
        'description': 'Stele căzătoare și praf stelar animat pe fundal.',
        'price': 7000,
        'icon': 'fa-meteor',
        'color': '#9933ff',
        'type': 'profile_banner_style',
        'value': 'banner-stars'
    },
    {
        'id': 'banner_cs2',
        'name': 'Banner CS2 Operations',
        'description': 'Fundal cu tematică militară Counter-Strike 2, tonuri aspre și fum animat.',
        'price': 4000,
        'icon': 'fa-gun',
        'color': '#d49524',
        'type': 'profile_banner_style',
        'value': 'banner-cs2'
    },
    {
        'id': 'bframe_neon',
        'name': 'Ramă Banner Neon Cyan',
        'description': 'Încadrează banner-ul tău cu o linie cyberpunk luminoasă.',
        'price': 3000,
        'icon': 'fa-square-full',
        'color': '#00e5ff',
        'type': 'banner_frame',
        'value': 'bframe-neon'
    },
    {
        'id': 'bframe_gold',
        'name': 'Ramă Banner Gold',
        'description': 'O ramă luxoasă aurie cu sclipiri pentru banner.',
        'price': 5000,
        'icon': 'fa-gem',
        'color': '#ffcc00',
        'type': 'banner_frame',
        'value': 'bframe-gold'
    },
    {
        'id': 'bframe_glitch',
        'name': 'Ramă Banner Glitch',
        'description': 'O ramă instabilă roșu/albastru cu efecte distorsionate.',
        'price': 4000,
        'icon': 'fa-bug',
        'color': '#ff0055',
        'type': 'banner_frame',
        'value': 'bframe-glitch'
    },
    {
        'id': 'theme_cs2',
        'name': 'Temă Chat CS2',
        'description': 'Stil militar, culori închise și accente aurii/portocalii specifice CS2.',
        'price': 3000,
        'icon': 'fa-gun',
        'color': '#d49524',
        'type': 'message_theme',
        'value': 'theme-cs'
    },
    {
        'id': 'theme_pubg',
        'name': 'Temă Chat PUBG',
        'description': 'Temă Battle Royale cu accente galbene și nuanțe aspre, gata de luptă.',
        'price': 3000,
        'icon': 'fa-parachute-box',
        'color': '#f2a900',
        'type': 'message_theme',
        'value': 'theme-pubg'
    },
    {
        'id': 'theme_eafc',
        'name': 'Temă Chat EA FC 2026',
        'description': 'Stil sportiv premium cu gradient verde neon și albastru marin.',
        'price': 3500,
        'icon': 'fa-futbol',
        'color': '#00ff66',
        'type': 'message_theme',
        'value': 'theme-eafc'
    }
]

# Pachete de emoji & stickere pentru chat (catalog comun web + mobil)
from app.chat_assets import shop_entries as _chat_shop_entries
SHOP_ITEMS.extend(_chat_shop_entries())

SHOP_CATEGORIES = [
    {'id': 'badge', 'name': 'Insigne Exclusive', 'icon': 'fa-shield'},
    {'id': 'emoji_pack', 'name': 'Emoji Chat', 'icon': 'fa-face-smile'},
    {'id': 'sticker_pack', 'name': 'Stickere Chat', 'icon': 'fa-note-sticky'},
    {'id': 'profile_color', 'name': 'Culori Profil Neon', 'icon': 'fa-palette'},
    {'id': 'profile_font', 'name': 'Fonturi doar pentru Nume', 'icon': 'fa-font'},
    {'id': 'site_font', 'name': 'Fonturi pentru Tot Site-ul', 'icon': 'fa-globe'},
    {'id': 'profile_animation', 'name': 'Animații Profil', 'icon': 'fa-wand-magic-sparkles'},
    {'id': 'profile_frame', 'name': 'Rame Profil', 'icon': 'fa-crop-simple'},
    {'id': 'profile_banner_style', 'name': 'Efecte Bannere', 'icon': 'fa-panorama'},
    {'id': 'banner_frame', 'name': 'Rame Pentru Bannere', 'icon': 'fa-object-group'},
    {'id': 'message_theme', 'name': 'Teme Chat', 'icon': 'fa-comment-dots'}
]

@shop.route('/')
@login_required
def index():
    try:
        purchased_items = json.loads(current_user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased_items = []

    cats_with_stats = []
    for cat in SHOP_CATEGORIES:
        cat_items = [i for i in SHOP_ITEMS if i.get('type') == cat['id']]
        count = len(cat_items)
        min_price = min([i.get('price', 0) for i in cat_items]) if cat_items else 0
        owned = sum(1 for i in cat_items if i.get('id') in purchased_items)
        
        cat_copy = dict(cat)
        cat_copy['count'] = count
        cat_copy['min_price'] = min_price
        cat_copy['owned'] = owned
        cats_with_stats.append(cat_copy)
        
    return render_template('shop/index.html', categories=cats_with_stats)

@shop.route('/category/<cat_id>')
@login_required
def category(cat_id):
    category = next((c for c in SHOP_CATEGORIES if c['id'] == cat_id), None)
    if not category:
        flash('Categoria nu a fost găsită.', 'danger')
        return redirect(request.referrer or url_for('shop.index'))
        
    try:
        purchased_items = json.loads(current_user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased_items = []
        
    category_items = [i for i in SHOP_ITEMS if i['type'] == cat_id]
        
    return render_template('shop/category.html', category=category, items=category_items, purchased_items=purchased_items)

@shop.route('/buy/<item_id>', methods=['POST'])
@login_required
def buy(item_id):
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        flash('Obiectul nu a fost găsit.', 'danger')
        return redirect(request.referrer or url_for('shop.index'))
        
    try:
        purchased = json.loads(current_user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased = []
        
    if item_id in purchased:
        flash('Deții deja acest obiect!', 'warning')
        return redirect(request.referrer or url_for('shop.index'))
        
    current_coins = current_user.coins or 0
    if current_coins < item['price']:
        flash('Nu ai suficiente puncte GP!', 'danger')
        return redirect(request.referrer or url_for('shop.index'))
        
    # Procesare tranzacție
    current_user.coins = current_coins - item['price']
    purchased.append(item_id)
    current_user.purchased_items = json.dumps(purchased)
    
    # Aplicare efect
    if item['type'] == 'badge':
        badges = current_user.badges.split(',') if current_user.badges else []
        badge_name = item.get('value', 'VIP')
        if badge_name not in badges:
            badges.append(badge_name)
            current_user.badges = ','.join(badges)
    elif item['type'] == 'profile_color':
        current_user.profile_color = item['value']
    elif item['type'] == 'profile_font':
        current_user.profile_font = item['value']
    elif item['type'] == 'site_font':
        current_user.site_font = item['value']
    elif item['type'] == 'profile_animation':
        current_user.profile_animation = item['value']
    elif item['type'] == 'profile_frame':
        current_user.profile_frame = item['value']
    elif item['type'] == 'profile_banner_style':
        current_user.profile_banner_style = item['value']
    elif item['type'] == 'banner_frame':
        current_user.banner_frame = item['value']
    elif item['type'] == 'message_theme':
        current_user.message_theme = item['value']
        
    db.session.commit()
    flash(f'Ai cumpărat cu succes: {item["name"]}!', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/equip/<item_id>', methods=['POST'])
@login_required
def equip(item_id):
    # Echipare simpla daca mai tarziu se adauga inventar, 
    # deocamdata profil color se echipeaza automat la cumpărare.
    # Acest endpoint este pus pentru utilitate viitoare.
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        flash('Obiect invalid.', 'danger')
        return redirect(request.referrer or url_for('shop.index'))
        
    try:
        purchased = json.loads(current_user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased = []
        
    if item_id not in purchased:
        flash('Nu deții acest obiect!', 'danger')
        return redirect(request.referrer or url_for('shop.index'))
        
    if item['type'] == 'profile_color':
        current_user.profile_color = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'profile_font':
        current_user.profile_font = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'site_font':
        current_user.site_font = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'profile_animation':
        current_user.profile_animation = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'profile_frame':
        current_user.profile_frame = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'profile_banner_style':
        current_user.profile_banner_style = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'banner_frame':
        current_user.banner_frame = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
    elif item['type'] == 'message_theme':
        current_user.message_theme = item['value']
        db.session.commit()
        flash(f'Ai echipat: {item["name"]}', 'success')
        
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_color', methods=['POST'])
@login_required
def unequip_color():
    current_user.profile_color = ''
    db.session.commit()
    flash('Culoarea numelui a fost resetată.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_font', methods=['POST'])
@login_required
def unequip_font():
    current_user.profile_font = ''
    db.session.commit()
    flash('Fontul numelui a fost resetat.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_site_font', methods=['POST'])
@login_required
def unequip_site_font():
    current_user.site_font = ''
    db.session.commit()
    flash('Fontul site-ului a fost resetat.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_animation', methods=['POST'])
@login_required
def unequip_animation():
    current_user.profile_animation = ''
    db.session.commit()
    flash('Animația a fost resetată.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_frame', methods=['POST'])
@login_required
def unequip_frame():
    current_user.profile_frame = ''
    db.session.commit()
    flash('Rama a fost resetată.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_banner', methods=['POST'])
@login_required
def unequip_banner():
    current_user.profile_banner_style = ''
    db.session.commit()
    flash('Banner-ul premium a fost resetat.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_banner_frame', methods=['POST'])
@login_required
def unequip_banner_frame():
    current_user.banner_frame = ''
    db.session.commit()
    flash('Rama banner-ului a fost resetată.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_message_theme', methods=['POST'])
@login_required
def unequip_message_theme():
    current_user.message_theme = ''
    db.session.commit()
    flash('Tema de chat a fost resetată.', 'success')
    return redirect(request.referrer or url_for('shop.index'))

@shop.route('/unequip_item/<item_id>', methods=['POST'])
@login_required
def unequip_item_action(item_id):
    from flask import request
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        flash('Obiectul nu a fost găsit.', 'danger')
        return redirect(request.referrer or url_for('shop.index'))

    if item['type'] == 'profile_color': current_user.profile_color = ''
    elif item['type'] == 'profile_font': current_user.profile_font = ''
    elif item['type'] == 'site_font': current_user.site_font = ''
    elif item['type'] == 'profile_animation': current_user.profile_animation = ''
    elif item['type'] == 'profile_frame': current_user.profile_frame = ''
    elif item['type'] == 'profile_banner_style': current_user.profile_banner_style = ''
    elif item['type'] == 'banner_frame': current_user.banner_frame = ''
    elif item['type'] == 'message_theme': current_user.message_theme = ''
    
    from app import db
    db.session.commit()
    flash(f'Ai dezactivat: {item["name"]}', 'success')
    return redirect(request.referrer or url_for('shop.index'))
