import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Add group_name to tournament_participants
    try:
        cursor.execute("ALTER TABLE tournament_participants ADD COLUMN group_name VARCHAR(10)")
        print("Added group_name to tournament_participants")
    except Exception as e:
        print(f"Error adding group_name to tournament_participants: {e}")
        
    # Add group_name to matches
    try:
        cursor.execute("ALTER TABLE matches ADD COLUMN group_name VARCHAR(10)")
        print("Added group_name to matches")
    except Exception as e:
        print(f"Error adding group_name to matches: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
