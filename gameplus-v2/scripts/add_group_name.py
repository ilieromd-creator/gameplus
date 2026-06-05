import sqlite3
import os

db_path = os.path.join('instance', 'gameplus.db')

def add_column():
    print(f"Connecting to {db_path}...")
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE tournament_participants ADD COLUMN group_name TEXT")
        print("Column group_name added successfully!")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    add_column()
