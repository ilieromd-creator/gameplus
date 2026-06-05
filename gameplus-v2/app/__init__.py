from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from flask_socketio import SocketIO
from config import config
import os
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
migrate = Migrate()
socketio = SocketIO()
cache = Cache()
limiter = Limiter(key_func=get_remote_address, default_limits=[])
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Trebuie să fii autentificat!'
login_manager.login_message_category = 'warning'

def create_app(config_name=None):
    app = Flask(__name__)
    # Dacă nu primim config explicit, îl citim din FLASK_CONFIG (.env).
    # Fallback pe 'default' (development) dacă variabila lipsește.
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')
    selected_config = config.get(config_name, config['default'])
    selected_config.validate()
    app.config.from_object(selected_config)

    # ─── Sentry: monitorizare erori (backend) ───────────────
    # Se activează doar dacă SENTRY_DSN e setat în mediu/.env.
    # Prinde automat excepțiile din rutele Flask, SQLAlchemy și SocketIO.
    _sentry_dsn = app.config.get('SENTRY_DSN')
    if _sentry_dsn:
        try:
            import sentry_sdk
            from sentry_sdk.integrations.flask import FlaskIntegration
            from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

            sentry_sdk.init(
                dsn=_sentry_dsn,
                environment=app.config.get('SENTRY_ENVIRONMENT', 'development'),
                release=app.config.get('SENTRY_RELEASE') or None,
                integrations=[FlaskIntegration(), SqlalchemyIntegration()],
                traces_sample_rate=app.config.get('SENTRY_TRACES_SAMPLE_RATE', 0.1),
                send_default_pii=False,  # nu trimite date personale (IP, cookies) implicit
            )
        except ImportError:
            app.logger.warning('SENTRY_DSN setat, dar sentry-sdk nu e instalat (pip install "sentry-sdk[flask]").')

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app)
    
    redis_url = os.environ.get('REDIS_URL')
    if redis_url:
        app.config['CACHE_TYPE'] = 'RedisCache'
        app.config['CACHE_REDIS_URL'] = redis_url
    else:
        app.config['CACHE_TYPE'] = 'SimpleCache'
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300
    cache.init_app(app)

    # Rate limiter — folosește Redis dacă e disponibil (recomandat pentru
    # producție, ca limitele să fie partajate între workeri/procese).
    # Fallback pe memorie pentru development.
    if redis_url:
        app.config['RATELIMIT_STORAGE_URI'] = redis_url
    limiter.init_app(app)

    from app.main import main as main_bp
    app.register_blueprint(main_bp)

    from app.auth import auth as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.tournaments import tournaments as tournaments_bp
    app.register_blueprint(tournaments_bp, url_prefix='/turnee')

    from app.admin import admin as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')

    from app.teams import teams as teams_bp
    app.register_blueprint(teams_bp, url_prefix='/echipe')

    from app.api import api as api_bp
    app.register_blueprint(api_bp, url_prefix='/api')

    from app.shop import shop as shop_bp
    app.register_blueprint(shop_bp, url_prefix='/shop')



    from app import chat_events, global_events

    # Handler prietenos pentru rate limit depășit (429 Too Many Requests).
    # Pe formulare HTML → flash + redirect; pe API → JSON.
    @app.errorhandler(429)
    def ratelimit_handler(e):
        from flask import request, flash, redirect, jsonify
        if request.path.startswith('/api'):
            return jsonify(error='Prea multe cereri. Încearcă mai târziu.'), 429
        flash('Prea multe încercări. Așteaptă un minut și încearcă din nou.', 'danger')
        return redirect(request.referrer or '/'), 429

    with app.app_context():
        if app.config['AUTO_CREATE_DB']:
            db.create_all()

        if app.config['SEED_DEFAULT_DATA']:
            _seed_default_data()

    @app.context_processor
    def inject_globals():
        import json
        import os
        from app.models import Match
        
        announcement_path = os.path.join(app.root_path, 'announcement.json')
        announcement = ""
        if os.path.exists(announcement_path):
            try:
                with open(announcement_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    announcement = data.get('text', '')
            except (json.JSONDecodeError, OSError):
                pass
                
        # Get live matches
        try:
            live_matches = Match.query.filter_by(status='live').all()
        except Exception:
            live_matches = []
            
        return {
            'announcement': announcement,
            'live_matches': live_matches
        }

    # Custom Jinja filters
    def format_month_ro(dt):
        if not dt:
            return ""
        months_ro = {
            1: "Ian", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mai", 6: "Iun",
            7: "Iul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
        }
        return f"{months_ro.get(dt.month, '')} {dt.year}"
    app.jinja_env.filters['format_month_ro'] = format_month_ro

    return app





def _seed_default_data():
    from sqlalchemy import inspect

    try:
        inspector = inspect(db.engine)
        if 'achievements' not in inspector.get_table_names():
            return

        from app.main.utils import create_default_achievements
        create_default_achievements()
    except Exception:
        db.session.rollback()
