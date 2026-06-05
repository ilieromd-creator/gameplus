import sqlite3
import datetime
import os

db_path = os.path.join("instance", "gameplus.db")
if not os.path.exists(db_path):
    print(f"DB not found at {db_path}")
else:
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("ALTER TABLE matches ADD COLUMN created_at DATETIME;")
        conn.commit()
        conn.close()
        print("Column created_at added successfully.")
    except Exception as e:
        print(f"Error: {e}")
