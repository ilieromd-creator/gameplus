from app import create_app, db
from app.models import User
app = create_app()
with app.app_context():
    print(" USER: \, User.query.get(1))

