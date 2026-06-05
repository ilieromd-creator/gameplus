import sqlite3
import os

db_path = os.path.join('instance', 'gameplus.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE tournaments ADD COLUMN winner_user_id INTEGER REFERENCES users(id)")
    print("Added winner_user_id column")
except Exception as e:
    print(f"Error adding winner_user_id: {e}")

try:
    cursor.execute("ALTER TABLE tournaments ADD COLUMN winner_team_id INTEGER REFERENCES teams(id)")
    print("Added winner_team_id column")
except Exception as e:
    print(f"Error adding winner_team_id: {e}")

conn.commit()
conn.close()
print("Database updated.")
