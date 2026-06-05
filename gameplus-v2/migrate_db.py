from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    try:
        db.session.execute(text("ALTER TABLE tournaments ADD COLUMN perspective VARCHAR(50) DEFAULT 'FPP'"))
        db.session.commit()
        print("Migrarea a reusit: Coloana 'perspective' adaugata!")
    except Exception as e:
        db.session.rollback()
        print(f"Eroare la migrare (poate coloana exista deja): {e}")
