import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db

app = create_app()
with open(os.path.join(os.path.dirname(os.path.dirname(__file__)), "real_db.txt"), "w") as f:
    with app.app_context():
        f.write("URI: " + str(app.config.get('SQLALCHEMY_DATABASE_URI')) + "\n")
        f.write("URL: " + str(db.engine.url) + "\n")
        try:
            res = db.session.execute(db.text("PRAGMA table_info(users)"))
            f.write("users columns: " + str([row[1] for row in res]) + "\n")
        except Exception as e:
            f.write("users error: " + str(e) + "\n")
            
        try:
            res = db.session.execute(db.text("PRAGMA table_info(tournaments)"))
            f.write("tournaments columns: " + str([row[1] for row in res]) + "\n")
        except Exception as e:
            f.write("tournaments error: " + str(e) + "\n")
            
        try:
            res = db.session.execute(db.text("PRAGMA database_list"))
            f.write("databases: " + str([row for row in res]) + "\n")
        except Exception as e:
            f.write("databases error: " + str(e) + "\n")
