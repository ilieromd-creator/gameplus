import sqlite3
import os

db_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\instance\gameplus.db'

conn = sqlite3.connect(db_path)
c = conn.cursor()

try:
    c.execute("ALTER TABLE tournaments ADD COLUMN best_of INTEGER DEFAULT 1")
    print("Added best_of to tournaments")
except Exception as e:
    print(f"tournaments: {e}")

try:
    c.execute("ALTER TABLE matches ADD COLUMN games_data TEXT DEFAULT '[]'")
    print("Added games_data to matches")
except Exception as e:
    print(f"matches: {e}")

conn.commit()
conn.close()
print("Migration done for BO columns on instance/gameplus.db")
