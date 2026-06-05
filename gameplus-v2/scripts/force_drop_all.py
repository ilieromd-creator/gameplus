import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from app import create_app, db
from app.models import User, Tournament, Match, Team

app = create_app()
with app.app_context():
    print("Dropping all tables from the connected DB...")
    db.drop_all()
    print("Creating all tables from scratch...")
    db.create_all()
    print("Done! The database is now perfectly synchronized with models.py")
