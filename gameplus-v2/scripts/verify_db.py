import sys
import os
import traceback

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from app import db
from sqlalchemy import text

app = create_app()
with app.app_context():
    print("DB URI:", app.config['SQLALCHEMY_DATABASE_URI'])
    engine = db.engine
    with engine.begin() as conn:
        try:
            conn.execute(text("ALTER TABLE tournaments ADD COLUMN best_of INTEGER DEFAULT 1"))
            print("Successfully added best_of!")
        except Exception as e:
            print("Failed to add best_of:")
            traceback.print_exc()
        
        try:
            res = conn.execute(text("PRAGMA table_info(tournaments)"))
            print("Columns in tournaments:", [row[1] for row in res])
        except Exception as e:
            pass
