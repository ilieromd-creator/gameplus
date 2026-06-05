import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db

app = create_app()
with app.app_context():
    print("SQLALCHEMY_DATABASE_URI=", app.config['SQLALCHEMY_DATABASE_URI'])
    print("Engine DB URL=", db.engine.url)
    
    import sqlite3
    for root, dirs, files in os.walk(os.path.dirname(os.path.dirname(__file__))):
        for f in files:
            if f.endswith('.db'):
                print("FOUND DB FILE:", os.path.join(root, f))
