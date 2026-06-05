from app import create_app, db

def run_migrations():
    app = create_app()
    with app.app_context():
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        
        print("Verific baza de date...")
        
        try:
            if 'users' in inspector.get_table_names():
                u_cols = [c['name'] for c in inspector.get_columns('users')]
                if 'last_seen' not in u_cols:
                    print("Adaug coloana 'last_seen' în tabela users...")
                    db.session.execute(db.text("ALTER TABLE users ADD COLUMN last_seen DATETIME"))
                    db.session.commit()
                    
            if 'tournament_participants' in inspector.get_table_names():
                tp_cols = [c['name'] for c in inspector.get_columns('tournament_participants')]
                if 'group_name' not in tp_cols:
                    print("Adaug coloana 'group_name' în tabela tournament_participants...")
                    db.session.execute(db.text("ALTER TABLE tournament_participants ADD COLUMN group_name VARCHAR(10)"))
                    db.session.commit()
            
            if 'tournaments' in inspector.get_table_names():
                t_cols = [c['name'] for c in inspector.get_columns('tournaments')]
                if 'sponsor1_link' not in t_cols:
                    db.session.execute(db.text("ALTER TABLE tournaments ADD COLUMN sponsor1_link VARCHAR(255)"))
                    db.session.commit()
                if 'sponsor2_link' not in t_cols:
                    db.session.execute(db.text("ALTER TABLE tournaments ADD COLUMN sponsor2_link VARCHAR(255)"))
                    db.session.commit()
                    
            print("Toate coloanele au fost adăugate cu succes!")
        except Exception as e:
            db.session.rollback()
            print(f"Eroare la migrare (Asigură-te că serverul Flask este OPRIT!): {e}")

if __name__ == '__main__':
    run_migrations()
