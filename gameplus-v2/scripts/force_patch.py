import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'gameplus.db')
if not os.path.exists(db_path):
    print(f"No DB found at {db_path}")
    # try root
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'gameplus.db')

if os.path.exists(db_path):
    print(f"Patching DB at {db_path}")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    alters = [
        "ALTER TABLE users ADD COLUMN wins INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN losses INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN trophies_count INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN elo_rating INTEGER DEFAULT 1000",
        "ALTER TABLE users ADD COLUMN current_win_streak INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN highest_win_streak INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN city VARCHAR(100) DEFAULT ''",
        "ALTER TABLE teams ADD COLUMN wins INTEGER DEFAULT 0",
        "ALTER TABLE teams ADD COLUMN losses INTEGER DEFAULT 0",
        "ALTER TABLE teams ADD COLUMN trophies_count INTEGER DEFAULT 0",
        "ALTER TABLE teams ADD COLUMN elo_rating INTEGER DEFAULT 1000",
        "ALTER TABLE teams ADD COLUMN current_win_streak INTEGER DEFAULT 0",
        "ALTER TABLE teams ADD COLUMN highest_win_streak INTEGER DEFAULT 0",
        "ALTER TABLE teams ADD COLUMN city VARCHAR(100) DEFAULT ''",
        "ALTER TABLE tournaments ADD COLUMN best_of INTEGER DEFAULT 1",
        "ALTER TABLE matches ADD COLUMN games_data TEXT DEFAULT '[]'"
    ]
    for alt in alters:
        try:
            c.execute(alt)
            print("Success:", alt)
        except Exception as e:
            print("Failed:", alt, e)
    conn.commit()
    conn.close()
    print("Done patching.")
else:
    print("Could not find any gameplus.db file!")
