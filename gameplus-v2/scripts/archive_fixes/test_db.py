from app import create_app, db
from app.models import BRMatch
app = create_app()
with app.app_context():
    print("BRMatch count:", BRMatch.query.count())
