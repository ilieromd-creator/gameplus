import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from app import db
from sqlalchemy import text

app = create_app()
with app.app_context():
    print("Database URI:", app.config['SQLALCHEMY_DATABASE_URI'])
    engine = db.engine
    with engine.begin() as conn:
        cols = {
            'users': {
                'wins': 'INTEGER DEFAULT 0',
                'losses': 'INTEGER DEFAULT 0',
                'trophies_count': 'INTEGER DEFAULT 0',
                'elo_rating': 'INTEGER DEFAULT 1000',
                'current_win_streak': 'INTEGER DEFAULT 0',
                'highest_win_streak': 'INTEGER DEFAULT 0',
                'city': "VARCHAR(100) DEFAULT ''"
            },
            'teams': {
                'wins': 'INTEGER DEFAULT 0',
                'losses': 'INTEGER DEFAULT 0',
                'trophies_count': 'INTEGER DEFAULT 0',
                'elo_rating': 'INTEGER DEFAULT 1000',
                'current_win_streak': 'INTEGER DEFAULT 0',
                'highest_win_streak': 'INTEGER DEFAULT 0',
                'city': "VARCHAR(100) DEFAULT ''"
            },
            'tournaments': {
                'best_of': 'INTEGER DEFAULT 1'
            },
            'matches': {
                'games_data': "TEXT DEFAULT '[]'"
            }
        }
        for table, columns in cols.items():
            for col, col_type in columns.items():
                try:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}"))
                    print(f"Added {col} to {table}")
                except Exception as e:
                    pass
    print("Database patch applied.")
