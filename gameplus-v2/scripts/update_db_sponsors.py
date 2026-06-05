import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Add sponsor1_file and sponsor2_file to tournaments table
    try:
        cursor.execute("ALTER TABLE tournaments ADD COLUMN sponsor1_file VARCHAR(100)")
        print("Added sponsor1_file column")
    except Exception as e:
        print(f"Error adding sponsor1_file: {e}")
        
    try:
        cursor.execute("ALTER TABLE tournaments ADD COLUMN sponsor2_file VARCHAR(100)")
        print("Added sponsor2_file column")
    except Exception as e:
        print(f"Error adding sponsor2_file: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
