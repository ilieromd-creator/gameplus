import sqlite3
import sys

try:
    conn = sqlite3.connect('/var/www/gameplus-v2/instance/gameplus.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    cols = [c[1] for c in cursor.fetchall()]
    
    if "message_theme" not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN message_theme VARCHAR(50)")
        print("Column 'message_theme' added successfully.")
    else:
        print("Column 'message_theme' already exists.")
        
    conn.commit()
    conn.close()
except Exception as e:
    print("Error:", e)
    sys.exit(1)
