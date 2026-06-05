import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db

app = create_app()
with app.app_context():
    with open("db_loc.txt", "w") as f:
        f.write("SQLALCHEMY_DATABASE_URI: " + str(app.config.get('SQLALCHEMY_DATABASE_URI')) + "\n")
        f.write("Database Engine URL: " + str(db.engine.url) + "\n")
        res = db.session.execute(db.text("PRAGMA database_list"))
        for row in res:
            f.write("Database list row: " + str(row) + "\n")
