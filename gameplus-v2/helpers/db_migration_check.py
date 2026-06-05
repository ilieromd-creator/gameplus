"""Helper: Check Alembic DB revision vs head

Place this file in your Flask project (adjust imports) and run it before starting the server in CI.

Usage:
  - Set `APP_IMPORT` to the module that exposes `create_app`.
  - Or run from app root and adjust import lines below.

This script tries to read the current DB revision and the Alembic head and fails with non-zero exit code if they differ.
"""
import os
import sys
from sqlalchemy import create_engine, text
from alembic.config import Config
from alembic.script import ScriptDirectory
from alembic.runtime.environment import EnvironmentContext

# CONFIGURATION: update these values for your project
APP_IMPORT = os.environ.get('APP_IMPORT')  # e.g. "app:create_app"
DATABASE_URL = os.environ.get('DATABASE_URL')  # fallback to read from config
ALEMBIC_INI = os.environ.get('ALEMBIC_INI', 'alembic.ini')


def get_db_url_from_app():
    if not APP_IMPORT:
        return None
    module_name, factory = APP_IMPORT.split(':')
    mod = __import__(module_name, fromlist=[factory])
    create_app = getattr(mod, factory)
    app = create_app()
    return app.config.get('SQLALCHEMY_DATABASE_URI')


def main():
    db_url = DATABASE_URL or get_db_url_from_app()
    if not db_url:
        print('ERROR: set DATABASE_URL or APP_IMPORT to detect DB URL')
        sys.exit(2)

    engine = create_engine(db_url)

    alembic_cfg = Config(ALEMBIC_INI)
    script = ScriptDirectory.from_config(alembic_cfg)

    def _get_current_rev(connection):
        ctx = EnvironmentContext(alembic_cfg, script)
        with ctx._ensure_version_table(connection):
            result = connection.execute(text("SELECT version_num FROM alembic_version"))
            row = result.fetchone()
            return row[0] if row else None

    with engine.connect() as conn:
        try:
            current = _get_current_rev(conn)
        except Exception as e:
            print('Could not read alembic_version table:', e)
            sys.exit(3)

    heads = ','.join(script.get_heads())

    print('DB current revision:', current)
    print('Alembic head(s):', heads)

    if current not in script.get_heads():
        print('MIGRATION MISMATCH: DB is not at alembic head.')
        sys.exit(1)

    print('OK: DB is at alembic head')


if __name__ == '__main__':
    main()
