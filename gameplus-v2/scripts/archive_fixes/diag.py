from app import create_app, db
from app.models import User
from flask import current_app
app = create_app()
with app.app_context():
    with open('diag_output.txt', 'w') as f:
        f.write("DB URI: " + str(current_app.config['SQLALCHEMY_DATABASE_URI']) + "\n")
        try:
            users = User.query.all()
            f.write("Users in DB: " + str([(u.username, u.is_admin) for u in users]) + "\n")
        except Exception as e:
            f.write("Error querying users: " + str(e) + "\n")
