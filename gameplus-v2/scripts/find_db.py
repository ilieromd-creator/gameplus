import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db

app = create_app()
with app.app_context():
    print("SQLALCHEMY_DATABASE_URI:", app.config['SQLALCHEMY_DATABASE_URI'])
    print("Database Engine URL:", db.engine.url)
    print("Database Engine URL database:", db.engine.url.database)
    
    # Let's query sqlite for the file it's using
    res = db.session.execute(db.text("PRAGMA database_list"))
    for row in res:
        print("Database list row:", row)
