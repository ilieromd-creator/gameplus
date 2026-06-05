"""
Script de migrare BD — adaugă toate coloanele lipsă.
Rulează o singură dată: python fix_all_bugs.py
"""
import sqlite3
import os
import sys

DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'gameplus.db')

def column_exists(cursor, table, column):
    cursor.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cursor.fetchall()]
    return column in cols

def run():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Nu am găsit baza de date la: {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    migrations = [
        # table, column, definition
        ('tournament_participants', 'group_name',  "VARCHAR(10)"),
        ('tournament_participants', 'eliminated',  "BOOLEAN DEFAULT 0"),
        ('tournaments',            'location_type',"VARCHAR(20) DEFAULT 'online'"),
        ('tournaments',            'currency',     "VARCHAR(10) DEFAULT 'MDL'"),
        ('tournaments',            'best_of',      "INTEGER DEFAULT 1"),
        ('matches',                'stream_url',   "VARCHAR(255)"),
        ('matches',                'scheduled_at', "DATETIME"),
        ('matches',                'games_data',   "TEXT DEFAULT '[]'"),
        ('matches',                'group_name',   "VARCHAR(10)"),
        ('users',                  'is_banned',    "BOOLEAN DEFAULT 0"),
        ('users',                  'last_login_reward_at', "DATETIME"),
        ('users',                  'elo_rating',   "INTEGER DEFAULT 1000"),
        ('users',                  'current_win_streak',  "INTEGER DEFAULT 0"),
        ('users',                  'highest_win_streak',  "INTEGER DEFAULT 0"),
        ('users',                  'trophies_count', "INTEGER DEFAULT 0"),
        ('users',                  'city',          "VARCHAR(100) DEFAULT ''"),
        ('users',                  'coins',         "INTEGER DEFAULT 0"),
        ('users',                  'purchased_items', "TEXT DEFAULT '[]'"),
        ('users',                  'profile_color', "VARCHAR(50) DEFAULT ''"),
        ('teams',                  'elo_rating',    "INTEGER DEFAULT 1000"),
        ('teams',                  'current_win_streak', "INTEGER DEFAULT 0"),
        ('teams',                  'highest_win_streak', "INTEGER DEFAULT 0"),
        ('teams',                  'city',          "VARCHAR(100) DEFAULT ''"),
    ]

    added = 0
    skipped = 0
    for table, col, defn in migrations:
        # check table exists
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
        if not c.fetchone():
            print(f"  [SKIP] Tabelul '{table}' nu există.")
            continue

        if not column_exists(c, table, col):
            try:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {defn}")
                print(f"  [OK] Adăugat: {table}.{col}")
                added += 1
            except Exception as e:
                print(f"  [ERR] {table}.{col}: {e}")
        else:
            print(f"  [EXISTS] {table}.{col}")
            skipped += 1

    conn.commit()
    conn.close()
    print(f"\nGata! Adăugate: {added}, deja existente: {skipped}")

if __name__ == '__main__':
    print(f"Migrare BD: {DB_PATH}\n")
    run()
