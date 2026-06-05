from flask import render_template, redirect, url_for, flash, request, current_app
from datetime import datetime, timezone
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import auth
from app.models import User
from app import db, limiter
import os
import requests
import secrets
from urllib.parse import urlparse, urljoin


def is_safe_url(target):
    """
    Verifică dacă URL-ul de redirect este sigur (aparține aceluiași host).
    Previne atacurile de tip Open Redirect.

    Exemple:
      is_safe_url('/profil/ion')          → True   (cale relativă, safe)
      is_safe_url('http://phishing.com')  → False  (host extern, unsafe)
      is_safe_url('//evil.com/steal')     → False  (protocol-relative, unsafe)
    """
    if not target:
        return False
    ref_url  = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return (
        test_url.scheme in ('http', 'https')
        and ref_url.netloc == test_url.netloc
    )


DISCORD_CLIENT_ID = os.environ.get('DISCORD_CLIENT_ID', 'YOUR_DISCORD_CLIENT_ID')
DISCORD_CLIENT_SECRET = os.environ.get('DISCORD_CLIENT_SECRET', 'YOUR_DISCORD_CLIENT_SECRET')
DISCORD_REDIRECT_URI = os.environ.get('DISCORD_REDIRECT_URI', 'http://127.0.0.1:5005/auth/discord/callback')
DISCORD_API_BASE_URL = 'https://discord.com/api/v10'


@auth.route('/login', methods=['GET', 'POST'])
@limiter.limit('10 per minute', methods=['POST'])
@limiter.limit('30 per hour', methods=['POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.profile', username=current_user.username))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            if getattr(user, 'is_banned', False):
                flash('Contul tău a fost suspendat. Contactează un administrator.', 'danger')
                return render_template('auth/login.html')
            login_user(user, remember=True)
            user.last_seen = datetime.now(timezone.utc)
            db.session.commit()
            flash(f'Bun venit înapoi, {user.username}!', 'success')
            next_page = request.args.get('next')
            if not is_safe_url(next_page):
                next_page = url_for('main.profile', username=user.username)
            return redirect(next_page)
        flash('Username sau parolă incorectă.', 'danger')
    return render_template('auth/login.html')


@auth.route('/register', methods=['GET', 'POST'])
@limiter.limit('5 per minute', methods=['POST'])
@limiter.limit('20 per hour', methods=['POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm', '')

        if not username or len(username) < 3:
            flash('Username-ul trebuie să aibă minim 3 caractere!', 'danger')
            return render_template('auth/register.html')
        if password != confirm:
            flash('Parolele nu coincid!', 'danger')
            return render_template('auth/register.html')
        if len(password) < 6:
            flash('Parola trebuie să aibă minim 6 caractere!', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(username=username).first():
            flash('Username-ul este deja folosit!', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(email=email).first():
            flash('Email-ul este deja înregistrat!', 'danger')
            return render_template('auth/register.html')

        user = User(username=username, email=email)
        user.set_password(password)

        # Profile fields from multi-step form
        user.country        = request.form.get('country', 'MD').strip()
        user.favorite_game  = request.form.get('favorite_game', '').strip()
        user.console        = request.form.get('console', 'PC').strip()
        user.bio            = request.form.get('bio', '').strip()
        user.social_discord = request.form.get('discord', '').strip()
        user.social_steam   = request.form.get('steam', '').strip()
        user.social_instagram = request.form.get('instagram', '').strip()
        user.social_tiktok  = request.form.get('tiktok', '').strip()

        # First user becomes admin automatically
        if User.query.count() == 0:
            user.is_admin = True

        db.session.add(user)
        db.session.commit()
        
        from app.main.utils import log_activity
        log_activity(user.id, 'register', f'<span style="font-weight: 700; color: white;">{user.username}</span> s-a alăturat comunității GamePlus!', '🎉')
        
        login_user(user)
        flash(f'Cont creat cu succes! Bun venit, {user.username}! 🎮', 'success')
        return redirect(url_for('main.profile', username=user.username))
    return render_template('auth/register.html')


@auth.route('/onboarding', methods=['GET', 'POST'])
@login_required
def onboarding():
    from app.main.routes import COUNTRIES
    if request.method == 'POST':
        current_user.country = request.form.get('country', 'MD').strip()
        current_user.favorite_game = request.form.get('favorite_game', '').strip()
        current_user.console = request.form.get('console', '').strip()
        current_user.social_discord = request.form.get('discord', '').strip()
        current_user.social_steam = request.form.get('steam', '').strip()
        current_user.bio = request.form.get('bio', '').strip()
        
        db.session.commit()
        flash('Profilul tău a fost actualizat!', 'success')
        return redirect(url_for('main.index'))
        
    return render_template('auth/onboarding.html', countries=COUNTRIES)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Ai ieșit din cont.', 'info')
    return redirect(url_for('main.index'))

@auth.route('/discord/login')
@limiter.limit('15 per minute')
def discord_login():
    import urllib.parse
    import os
    
    client_id = os.environ.get('DISCORD_CLIENT_ID')
    if not client_id:
        flash('Autentificarea Discord nu este configurata inca.', 'warning')
        return redirect(url_for('auth.login'))

    redirect_uri = url_for('auth.discord_callback', _external=True)
    
    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'identify email'
    }
    
    url = 'https://discord.com/api/oauth2/authorize?' + urllib.parse.urlencode(params)
    return redirect(url)

@auth.route('/discord/callback')
def discord_callback():
    import requests
    import os
    import uuid
    
    code = request.args.get('code')
    if not code:
        flash('Eroare la autentificarea cu Discord.', 'danger')
        return redirect(url_for('auth.login'))
        
    client_id = os.environ.get('DISCORD_CLIENT_ID')
    client_secret = os.environ.get('DISCORD_CLIENT_SECRET')
    if not client_id or not client_secret:
        flash('Autentificarea Discord nu este configurata inca.', 'warning')
        return redirect(url_for('auth.login'))

    redirect_uri = url_for('auth.discord_callback', _external=True)
    
    # Exchange code for token
    data = {
        'client_id': client_id,
        'client_secret': client_secret,
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': redirect_uri
    }
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    r = requests.post('https://discord.com/api/oauth2/token', data=data, headers=headers)
    token_data = r.json()
    
    if 'access_token' not in token_data:
        flash('Eroare la obținerea token-ului de la Discord.', 'danger')
        return redirect(url_for('auth.login'))
        
    access_token = token_data['access_token']
    
    # Get user profile
    headers = {
        'Authorization': f'Bearer {access_token}'
    }
    r = requests.get('https://discord.com/api/users/@me', headers=headers)
    profile = r.json()
    
    discord_id = profile['id']
    username = profile['username']
    email = profile.get('email')
    
    # Check if user exists by discord_id
    user = User.query.filter_by(discord_id=discord_id).first()
    
    if not user and email:
        # Check by email as fallback
        user = User.query.filter_by(email=email).first()
        if user:
            # Link Discord account
            user.discord_id = discord_id
            db.session.commit()
            
    if not user:
        # Create new user
        user = User(
            username=username,
            email=email or f"{discord_id}@discord.com",
            discord_id=discord_id
        )
        user.set_password(str(uuid.uuid4()))
        db.session.add(user)
        db.session.commit()
        
        # Log activity
        from app.main.utils import log_activity
        log_activity(user.id, 'register', f'<span style="font-weight: 700; color: white;">{user.username}</span> s-a alăturat prin Discord!', '🎉')
        
    # Download avatar from Discord
    avatar_hash = profile.get('avatar')
    if avatar_hash:
        avatar_url = f"https://cdn.discordapp.com/avatars/{discord_id}/{avatar_hash}.png"
        try:
            r_img = requests.get(avatar_url)
            if r_img.status_code == 200:
                # Delete old avatar if not default
                if user.avatar_file and user.avatar_file != 'default_user.png' and not user.avatar_file.startswith('http'):
                    old_path = os.path.join('app', 'static', 'profile_pics', user.avatar_file)
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except OSError:
                            pass
                
                filename = f"{uuid.uuid4().hex}.png"
                filepath = os.path.join('app', 'static', 'profile_pics', filename)
                with open(filepath, 'wb') as f:
                    f.write(r_img.content)
                user.avatar_file = filename
                db.session.commit()
        except Exception as e:
            print("Error downloading avatar:", e)

    login_user(user)
    flash(f'Te-ai conectat cu succes prin Discord, {user.username}!', 'success')
    return redirect(url_for('main.index'))
