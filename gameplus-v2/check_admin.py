from app import create_app, db
from app.models import User
app = create_app()
with app.app_context():
    users = User.query.all()
    for u in users:
        print(f"User: {u.username}, Has Password: {'Yes' if u.password_hash else 'No'}, Admin: {u.is_admin}")
