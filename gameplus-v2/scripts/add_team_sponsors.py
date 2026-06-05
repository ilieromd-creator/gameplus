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
        cursor.execute("ALTER TABLE teams ADD COLUMN sponsor1_file VARCHAR(100)")
        cursor.execute("ALTER TABLE teams ADD COLUMN sponsor2_file VARCHAR(100)")
        print("Sponsor columns added to teams table successfully.")
    except Exception as e:
        print("Error/Columns already exist:", e)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
