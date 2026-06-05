from app import create_app, db
from app.models import User, Team
app = create_app()
with app.app_context():
    u = User.query.filter_by(username='whoami').first()
    if u and u.memberships.first():
        t = u.memberships.first().team
        print(f"Team: {t.name}, Logo: '{t.logo_file}'")
    else:
        print("No team found for whoami")
