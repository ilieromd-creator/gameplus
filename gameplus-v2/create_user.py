from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    existing = User.query.filter_by(username='admin').first()
    if not existing:
        u = User(username='admin', email='admin@gameplus.com', level=100, xp=10000, is_admin=True)
        u.set_password('AdminGamePlus2026!')
        db.session.add(u)
        db.session.commit()
        print('Admin user created successfully!')
    else:
        print('Admin user already exists')
