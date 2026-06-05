import os
from datetime import timedelta

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def _env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {'1', 'true', 'yes', 'on'}


def _normalize_db_url(url):
    """
    Normalizează DATABASE_URL pentru SQLAlchemy.
    - Providerii (PlanetScale, Railway etc.) dau adesea scheme 'mysql://'.
      SQLAlchemy are nevoie de un driver explicit → folosim PyMySQL.
    - Heroku-style 'postgres://' → 'postgresql://' (pentru orice eventualitate).
    """
    if not url:
        return url
    if url.startswith('mysql://'):
        url = 'mysql+pymysql://' + url[len('mysql://'):]
    elif url.startswith('postgres://'):
        url = 'postgresql://' + url[len('postgres://'):]
    return url


def _engine_options(uri):
    """
    Opțiuni de engine SQLAlchemy. Pentru MySQL (PlanetScale) activăm:
    - pool_pre_ping: testează conexiunea înainte de folosire (evită 'server has gone away')
    - pool_recycle: reciclează conexiunile (PlanetScale închide conexiunile inactive)
    - SSL obligatoriu (PlanetScale acceptă doar conexiuni TLS).
    SQLite (dev) rămâne fără aceste opțiuni.
    """
    if not uri or not uri.startswith('mysql'):
        return {}
    opts = {
        'pool_pre_ping': True,
        'pool_recycle': int(os.environ.get('DB_POOL_RECYCLE', '280')),
    }
    # PlanetScale necesită TLS. Dacă URL-ul nu conține deja ssl, îl adăugăm.
    ssl_ca = os.environ.get('MYSQL_SSL_CA')  # ex: /etc/ssl/certs/ca-certificates.crt
    if 'ssl' not in uri.lower():
        if ssl_ca:
            opts['connect_args'] = {'ssl': {'ca': ssl_ca}}
        else:
            # Forțează TLS fără verificarea CA (suficient pentru PlanetScale managed).
            opts['connect_args'] = {'ssl': {'ssl_mode': 'REQUIRED'}}
    return opts


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = _normalize_db_url(os.environ.get('DATABASE_URL')) or 'sqlite:///gameplus.db'
    SQLALCHEMY_ENGINE_OPTIONS = _engine_options(SQLALCHEMY_DATABASE_URI)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    ONESIGNAL_APP_ID = os.environ.get('ONESIGNAL_APP_ID', '')
    AUTO_CREATE_DB = _env_bool('AUTO_CREATE_DB', False)
    SEED_DEFAULT_DATA = _env_bool('SEED_DEFAULT_DATA', True)

    # Sentry (monitorizare erori). Lasă SENTRY_DSN gol ca să dezactivezi.
    SENTRY_DSN = os.environ.get('SENTRY_DSN', '')
    SENTRY_ENVIRONMENT = os.environ.get('SENTRY_ENVIRONMENT', 'development')
    SENTRY_TRACES_SAMPLE_RATE = float(os.environ.get('SENTRY_TRACES_SAMPLE_RATE', '0.1'))
    SENTRY_RELEASE = os.environ.get('SENTRY_RELEASE', '')

    @classmethod
    def validate(cls):
        if not cls.SECRET_KEY:
            raise RuntimeError('SECRET_KEY must be set.')

class DevelopmentConfig(Config):
    DEBUG = True
    SECRET_KEY = Config.SECRET_KEY or 'dev-secret-key-change-me'
    AUTO_CREATE_DB = _env_bool('AUTO_CREATE_DB', True)

class ProductionConfig(Config):
    DEBUG = False

    @classmethod
    def validate(cls):
        super().validate()
        if cls.SECRET_KEY == 'dev-secret-key-change-me':
            raise RuntimeError('Production cannot use the development SECRET_KEY.')

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
