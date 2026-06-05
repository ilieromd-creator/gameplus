import os
import secrets
from flask import current_app
from werkzeug.utils import secure_filename
from PIL import Image, ImageOps, UnidentifiedImageError

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'webp', 'gif'}


def save_avatar(form_picture):
    if not form_picture or not form_picture.filename:
        raise ValueError("No file provided")
        
    filename = secure_filename(form_picture.filename)
    if not allowed_file(filename):
        raise ValueError("File type not allowed")

    random_hex = secrets.token_hex(8)
    picture_fn = random_hex + '.webp'

    profile_pics_path = os.path.join(current_app.root_path, 'static', 'profile_pics')
    if not os.path.exists(profile_pics_path):
        os.makedirs(profile_pics_path)

    picture_path = os.path.join(profile_pics_path, picture_fn)

    try:
        image = Image.open(form_picture)
    except UnidentifiedImageError:
        raise ValueError("Invalid image file")
    
    # Păstrează transparența pentru PNG-uri (nu face convert la RGB orb)
    if image.mode in ('RGBA', 'LA') or (image.mode == 'P' and 'transparency' in image.info):
        image = image.convert('RGBA')
    else:
        image = image.convert('RGB')
        
    # Folosim thumbnail pentru a păstra aspect ratio (nu va mai tăia imaginea într-un pătrat fix)
    image.thumbnail((400, 400), Image.Resampling.LANCZOS)
    
    image.save(picture_path, 'WEBP', quality=95)

    return picture_fn

def save_banner(form_picture):
    if not form_picture or not form_picture.filename:
        raise ValueError("No file provided")
        
    filename = secure_filename(form_picture.filename)
    if not allowed_file(filename):
        raise ValueError("File type not allowed")

    random_hex = secrets.token_hex(8)
    picture_fn = random_hex + '.webp'

    profile_pics_path = os.path.join(current_app.root_path, 'static', 'profile_pics')
    if not os.path.exists(profile_pics_path):
        os.makedirs(profile_pics_path)

    picture_path = os.path.join(profile_pics_path, picture_fn)

    try:
        image = Image.open(form_picture)
    except UnidentifiedImageError:
        raise ValueError("Invalid image file")
    
    if image.mode in ('RGBA', 'LA') or (image.mode == 'P' and 'transparency' in image.info):
        image = image.convert('RGBA')
    else:
        image = image.convert('RGB')
        
    # Crop or resize for banner (e.g., 1200x400)
    image = ImageOps.fit(image, (1200, 400), Image.Resampling.LANCZOS)
    
    image.save(picture_path, 'WEBP', quality=90)

    return picture_fn




def create_default_achievements():
    from app.models import Achievement
    from app import db

    defaults = [
        {'name': 'Primul Pas', 'description': 'Ai jucat primul tau meci pe platforma.', 'icon': 'target'},
        {'name': 'Campion', 'description': 'Ai castigat un turneu.', 'icon': 'trophy'},
        {'name': 'Veteran', 'description': 'Ai jucat cel putin 10 meciuri.', 'icon': 'medal'},
        {'name': 'Colecționar de Inimi', 'description': 'Ai primit 5 voturi pozitive la meciuri.', 'icon': 'heart'},
        {'name': 'Challenger', 'description': 'Ai trimis sau acceptat prima provocare la duel.', 'icon': 'swords'},
        {'name': 'Prietenos', 'description': 'Ai adaugat cel putin 3 prieteni.', 'icon': 'users'},
        {'name': 'Guraliv', 'description': 'Ai trimis un mesaj pe chat-ul unui turneu.', 'icon': 'message'},
        {'name': 'În Formă', 'description': 'Ai câștigat 5 meciuri la rând.', 'icon': 'fire'},
        {'name': 'De Neoprit', 'description': 'Ai câștigat 10 meciuri la rând.', 'icon': 'bolt'},
        {'name': 'Maestru', 'description': 'Ai jucat cel puțin 50 de meciuri.', 'icon': 'crown'},
        {'name': 'Legendă', 'description': 'Ai jucat cel puțin 100 de meciuri.', 'icon': 'star'},
        {'name': 'Dublu Campion', 'description': 'Ai câștigat 3 turnee.', 'icon': 'trophy'},
    ]

    for achievement in defaults:
        if not Achievement.query.filter_by(name=achievement['name']).first():
            db.session.add(Achievement(**achievement))
    db.session.commit()


def create_notification(user_id, title, message, type='info', action_url=None, commit=True):
    from app.models import Notification
    from app import db, socketio

    if not user_id:
        return None

    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=type,
        action_url=action_url
    )
    db.session.add(notification)
    db.session.flush()

    socketio.emit('notification:new', {
        'id': notification.id,
        'title': notification.title,
        'message': notification.message,
        'type': notification.type,
        'action_url': notification.action_url,
        'created_at': notification.created_at.strftime('%H:%M')
    }, room=f'user_{user_id}')

    if commit:
        db.session.commit()

    return notification


def add_xp(user_id, amount):
    from app.models import User
    from app import db

    if not user_id:
        return False

    user = User.query.get(user_id)
    if not user:
        return False

    user.xp += amount
    level_up = False

    while user.xp >= user.level * 500:
        user.xp -= user.level * 500
        user.level += 1
        level_up = True
        create_notification(
            user.id,
            'Nivel nou!',
            f'Ai avansat la nivelul {user.level}.',
            type='success',
            action_url=f'/profil/{user.username}',
            commit=False
        )

    db.session.commit()

    if level_up:
        log_activity(
            user.id,
            'level_up',
            f'<span style="font-weight: 700; color: white;">{user.username}</span> a avansat la nivelul <span style="color: var(--cyan); font-weight: 700;">{user.level}</span>!',
            'bolt'
        )

    return level_up


def grant_achievement(user_id, achievement_name):
    from app.models import Achievement, UserAchievement, User
    from app import db

    achievement = Achievement.query.filter_by(name=achievement_name).first()
    if not achievement:
        return False

    existing = UserAchievement.query.filter_by(user_id=user_id, achievement_id=achievement.id).first()
    if existing:
        return False

    db.session.add(UserAchievement(user_id=user_id, achievement_id=achievement.id))
    db.session.commit()

    user = User.query.get(user_id)
    if user:
        log_activity(
            user_id,
            'achievement_unlock',
            f'<span style="font-weight: 700; color: white;">{user.username}</span> a deblocat realizarea <span style="color: var(--orange); font-weight: 700;">{achievement.name}</span>!',
            'trophy'
        )
        create_notification(
            user_id,
            'Achievement deblocat',
            f'Ai deblocat: {achievement.name}.',
            type='achievement',
            action_url=f'/profil/{user.username}'
        )

    add_xp(user_id, 200)
    return True


def grant_badge(user_id, badge_name):
    from app.models import User
    from app import db

    if not badge_name:
        return False

    user = User.query.get(user_id)
    if not user:
        return False

    current_badges = [badge.strip() for badge in user.badges.split(',')] if user.badges else []
    if badge_name not in current_badges:
        current_badges.append(badge_name)
        user.badges = ', '.join(current_badges)
        db.session.commit()
        return True
    return False


def send_discord_webhook(content):
    import requests

    webhook_url = os.environ.get('DISCORD_WEBHOOK_URL')

    if not webhook_url:
        print('Discord webhook URL not set!')
        return False

    data = {
        'content': content,
        'username': 'GamePlus Bot'
    }

    try:
        response = requests.post(webhook_url, json=data)
        return response.status_code == 204
    except Exception as exc:
        print('Error sending Discord webhook:', exc)
        return False


def log_activity(user_id, action_type, message, icon='notify'):
    from app.models import Activity
    from app import db

    activity = Activity(
        user_id=user_id,
        action_type=action_type,
        message=message,
        icon=icon
    )
    db.session.add(activity)
    try:
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False
