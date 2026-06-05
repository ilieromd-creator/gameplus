import sqlite3
import os

def update_db():
    db_path = os.path.join('instance', 'gameplus.db')
    if not os.path.exists(db_path):
        print(f"DB not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    columns = [
        "social_telegram", "social_whatsapp", "social_youtube", 
        "social_tiktok", "social_instagram", "social_facebook", 
        "social_discord", "social_steam"
    ]
    for col in columns:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col} VARCHAR(150) DEFAULT ''")
            print(f"Added {col}")
        except Exception as e:
            print(f"Error adding {col}: {e}")
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
