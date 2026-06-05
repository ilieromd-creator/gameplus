import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db
from sqlalchemy import text
app = create_app()
with app.app_context():
    with db.engine.begin() as conn:
        conn.execute(text("ALTER TABLE tournaments ADD COLUMN best_of INTEGER DEFAULT 1"))
        conn.execute(text("ALTER TABLE matches ADD COLUMN games_data TEXT DEFAULT '[]'"))
    print("DONE FIXING TOURNAMENTS")
