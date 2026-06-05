from app import create_app, db
from sqlalchemy import text

app = create_app()
with app.app_context():
    print("Engine URL:", db.engine.url)
    
    columns_to_add = {
        'users': [
            ('wins', 'INTEGER DEFAULT 0'),
            ('losses', 'INTEGER DEFAULT 0'),
            ('trophies_count', 'INTEGER DEFAULT 0'),
            ('elo_rating', 'INTEGER DEFAULT 1000'),
            ('current_win_streak', 'INTEGER DEFAULT 0'),
            ('highest_win_streak', 'INTEGER DEFAULT 0'),
            ('city', 'VARCHAR(100) DEFAULT ""')
        ],
        'teams': [
            ('wins', 'INTEGER DEFAULT 0'),
            ('losses', 'INTEGER DEFAULT 0'),
            ('trophies_count', 'INTEGER DEFAULT 0'),
            ('elo_rating', 'INTEGER DEFAULT 1000'),
            ('current_win_streak', 'INTEGER DEFAULT 0'),
            ('highest_win_streak', 'INTEGER DEFAULT 0'),
            ('city', 'VARCHAR(100) DEFAULT ""')
        ]
    }
    
    for table, columns in columns_to_add.items():
        for col_name, col_type in columns:
            try:
                db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}"))
                print(f"Added {col_name} to {table}")
            except Exception as e:
                if 'duplicate column' in str(e).lower() or 'already exists' in str(e).lower():
                    print(f"Column {col_name} already exists in {table}.")
                else:
                    print(f"Error adding {col_name} to {table}: {e}")
    db.session.commit()
    print("Database schema update via SQLAlchemy finished.")
