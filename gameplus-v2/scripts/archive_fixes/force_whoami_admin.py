from app import create_app, db
from app.models import User
import sys
import os
import getpass
app = create_app()
with app.app_context():
    db.create_all()
    user = User.query.filter_by(username='WHOAMI').first()
    if not user:
        user = User.query.filter_by(username='whoami').first()
        
    admin_pass = os.environ.get('ADMIN_PASSWORD')
    if not admin_pass:
        admin_pass = getpass.getpass("Enter admin password for WHOAMI: ")
        if not admin_pass:
            print("Password cannot be empty.")
            sys.exit(1)

    if not user:
        user = User(username='WHOAMI', email='whoami@gameplus.com', level=100, xp=10000, is_admin=True)
        user.set_password(admin_pass)
        db.session.add(user)
    else:
        user.set_password(admin_pass)
        user.is_admin = True
    db.session.commit()
    print("WHOAMI is now admin!", flush=True)
