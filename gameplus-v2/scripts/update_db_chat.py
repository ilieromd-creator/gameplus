import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create tournament_chat_messages table
    try:
        cursor.execute('''
            CREATE TABLE tournament_chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tournament_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (tournament_id) REFERENCES tournaments(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        print("Created tournament_chat_messages table")
    except Exception as e:
        print(f"Error creating table: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
