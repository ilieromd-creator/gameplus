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
        cursor.execute("ALTER TABLE users ADD COLUMN avatar_file VARCHAR(100) DEFAULT 'default_user.png'")
        cursor.execute("ALTER TABLE users ADD COLUMN country VARCHAR(2) DEFAULT 'MD'")
        print("Columns added successfully.")
    except Exception as e:
        print("Error/Columns already exist:", e)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
