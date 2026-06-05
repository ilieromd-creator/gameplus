import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from flask_migrate import migrate, upgrade

app = create_app()
with app.app_context():
    try:
        print("Starting migration...")
        migrate(message="add missing columns")
        print("Migration created. Upgrading...")
        upgrade()
        print("Database upgrade complete.")
    except Exception as e:
        print("Error during migration:", e)
