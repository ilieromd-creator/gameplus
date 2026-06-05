import sqlite3
import os

def fix_table():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. Rename old table
        cursor.execute("ALTER TABLE tournament_participants RENAME TO _tournament_participants_old")
        
        # 2. Create new table with team_id nullable
        cursor.execute('''
            CREATE TABLE tournament_participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tournament_id INTEGER NOT NULL,
                team_id INTEGER,
                user_id INTEGER,
                seed INTEGER,
                registered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                eliminated BOOLEAN DEFAULT 0,
                FOREIGN KEY (tournament_id) REFERENCES tournaments(id),
                FOREIGN KEY (team_id) REFERENCES teams(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # 3. Copy data
        cursor.execute('''
            INSERT INTO tournament_participants (id, tournament_id, team_id, seed, registered_at, eliminated, user_id)
            SELECT id, tournament_id, team_id, seed, registered_at, eliminated, user_id FROM _tournament_participants_old
        ''')
        
        # 4. Drop old table
        cursor.execute("DROP TABLE _tournament_participants_old")
        
        print("Table tournament_participants updated successfully (team_id is now nullable)!")
    except Exception as e:
        print(f"Error during migration: {e}")
        conn.rollback()
        return
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    fix_table()
