import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db

app = create_app()
with app.app_context():
    print("URI:", app.config['SQLALCHEMY_DATABASE_URI'])
    print("URL:", db.engine.url)
    res = db.session.execute(db.text("PRAGMA table_info(users)"))
    print("users columns:", [row[1] for row in res])
    res = db.session.execute(db.text("PRAGMA table_info(tournaments)"))
    print("tournaments columns:", [row[1] for row in res])
    res = db.session.execute(db.text("PRAGMA database_list"))
    print("databases:", [row for row in res])
