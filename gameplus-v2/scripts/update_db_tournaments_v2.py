import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Add logo_file and bg_file to tournaments
    try:
        cursor.execute("ALTER TABLE tournaments ADD COLUMN logo_file VARCHAR(100) DEFAULT 'default_tournament.png'")
        print("Added logo_file to tournaments")
    except Exception as e:
        print(f"Error adding logo_file: {e}")
        
    try:
        cursor.execute("ALTER TABLE tournaments ADD COLUMN bg_file VARCHAR(100) DEFAULT 'default_tournament_bg.jpg'")
        print("Added bg_file to tournaments")
    except Exception as e:
        print(f"Error adding bg_file: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
