"""Adauga coloana `role` pe tabela users si o populeaza din is_admin.

Idempotent: poate fi rulat de mai multe ori fara efecte secundare.
Functioneaza atat pe MySQL (productie), cat si pe SQLite (dev), pentru ca
foloseste engine-ul aplicatiei prin SQLAlchemy.

Rulare:
    python scripts/add_user_role.py
"""
from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    # 1) Adauga coloana (daca nu exista deja)
    try:
        db.session.execute(text(
            "ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user'"))
        db.session.commit()
        print("[OK] Coloana 'role' a fost adaugata.")
    except Exception as e:
        db.session.rollback()
        print("[SKIP] Coloana 'role' exista probabil deja:", str(e)[:120])

    # 2) Backfill: adminii existenti devin role='admin'
    try:
        res = db.session.execute(text(
            "UPDATE users SET role='admin' "
            "WHERE is_admin = 1 AND (role IS NULL OR role = 'user')"))
        db.session.commit()
        print(f"[OK] Backfill admin -> role='admin' ({res.rowcount} randuri).")
    except Exception as e:
        db.session.rollback()
        print("[ERR] Backfill esuat:", str(e)[:120])

    print("Gata.")
