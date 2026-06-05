import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN discord_id VARCHAR(50) DEFAULT ''")
        print("Column discord_id added successfully.")
    except Exception as e:
        print("Error/Column already exists:", e)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
