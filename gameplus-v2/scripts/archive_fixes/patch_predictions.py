import sqlite3

db_path = 'C:/Users/tinek/.gemini/antigravity/scratch/gameplus-v2/instance/gameplus.db'

def patch_db():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE match_votes ADD COLUMN bet_amount INTEGER DEFAULT 0")
        print("Added bet_amount")
    except sqlite3.OperationalError as e:
        print("Error bet_amount:", e)
        
    try:
        cursor.execute("ALTER TABLE match_votes ADD COLUMN is_resolved BOOLEAN DEFAULT 0")
        print("Added is_resolved")
    except sqlite3.OperationalError as e:
        print("Error is_resolved:", e)
        
    conn.commit()
    conn.close()
    print("Done!")

if __name__ == '__main__':
    patch_db()
