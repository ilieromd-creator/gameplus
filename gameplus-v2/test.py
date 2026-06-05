from app import create_app
from app.models import User
app = create_app()
with app.app_context():
    u = User.query.first()
    print("User:", u)
    if u:
        print("Tournaments won:", u.tournaments_won)
    print("SUCCESS")
