import sqlite3
import os

db_path = 'instance/gameplus.db'

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
c = conn.cursor()

tables = {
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

for table, columns in tables.items():
    for col_name, col_type in columns:
        try:
            c.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}")
            print(f"Added {col_name} to {table}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"Column {col_name} already exists in {table}")
            else:
                print(f"Error adding {col_name} to {table}: {e}")

conn.commit()
conn.close()
print("Database schema update finished.")
