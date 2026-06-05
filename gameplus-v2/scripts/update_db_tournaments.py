import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Add type to tournaments
    try:
        cursor.execute("ALTER TABLE tournaments ADD COLUMN type VARCHAR(20) DEFAULT 'team'")
        print("Added type to tournaments")
    except Exception as e:
        print(f"Error adding type: {e}")
        
    # 2. Add user_id to tournament_participants
    try:
        cursor.execute("ALTER TABLE tournament_participants ADD COLUMN user_id INTEGER REFERENCES users(id)")
        print("Added user_id to tournament_participants")
    except Exception as e:
        print(f"Error adding user_id: {e}")

    # 3. Add user ids to matches
    try:
        cursor.execute("ALTER TABLE matches ADD COLUMN user1_id INTEGER REFERENCES users(id)")
        cursor.execute("ALTER TABLE matches ADD COLUMN user2_id INTEGER REFERENCES users(id)")
        cursor.execute("ALTER TABLE matches ADD COLUMN winner_user_id INTEGER REFERENCES users(id)")
        print("Added user ids to matches")
    except Exception as e:
        print(f"Error adding match user ids: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
