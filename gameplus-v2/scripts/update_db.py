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
        cursor.execute("ALTER TABLE teams ADD COLUMN logo_file VARCHAR(100) DEFAULT 'default_team.png'")
        cursor.execute("ALTER TABLE teams ADD COLUMN social_discord VARCHAR(150) DEFAULT ''")
        cursor.execute("ALTER TABLE teams ADD COLUMN social_twitter VARCHAR(150) DEFAULT ''")
        cursor.execute("ALTER TABLE teams ADD COLUMN social_instagram VARCHAR(150) DEFAULT ''")
        print("Columns added successfully.")
    except Exception as e:
        print("Error/Columns already exist:", e)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
