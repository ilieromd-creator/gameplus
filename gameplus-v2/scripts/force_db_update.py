import sqlite3
import os

db_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\instance\gameplus.db'

conn = sqlite3.connect(db_path)
c = conn.cursor()

def add_col(table, col, col_type):
    try:
        c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}")
        print(f"Added {col} to {table}")
    except Exception as e:
        print(f"Skipped {col} in {table}: {e}")

tables = ['users', 'teams']
cols = {
    'wins': 'INTEGER DEFAULT 0',
    'losses': 'INTEGER DEFAULT 0',
    'trophies_count': 'INTEGER DEFAULT 0',
    'elo_rating': 'INTEGER DEFAULT 1000',
    'current_win_streak': 'INTEGER DEFAULT 0',
    'highest_win_streak': 'INTEGER DEFAULT 0',
    'city': "VARCHAR(100) DEFAULT ''"
}

for table in tables:
    for col, col_type in cols.items():
        add_col(table, col, col_type)

conn.commit()
conn.close()
print("Migration done for instance/gameplus.db")
