import sqlite3
import glob
import os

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

for db in glob.glob('instance/*.db'):
    print(f"Checking {db}...")
    conn = sqlite3.connect(db)
    c = conn.cursor()
    for table, columns in tables.items():
        for col_name, col_type in columns:
            try:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}")
                print(f"  Added {col_name} to {table} in {db}")
            except sqlite3.OperationalError as e:
                pass # usually "duplicate column name" or "no such table"
    conn.commit()
    conn.close()
print("Finished checking all databases.")
