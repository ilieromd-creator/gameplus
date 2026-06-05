from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    try:
        user = User.query.get(1)
        print("Success! User:", user)
    except Exception as e:
        print("Error during query:")
        import traceback
        traceback.print_exc()
