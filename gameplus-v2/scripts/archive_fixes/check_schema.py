import sqlite3
import os

db_path = 'instance/gameplus.db'
if not os.path.exists(db_path):
    print(f"File not found: {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print("Columns in users table (instance/gameplus.db):")
    for col in columns:
        print(f"{col[1]} - {col[2]}")
    conn.close()

db_path2 = 'gameplus.db'
if not os.path.exists(db_path2):
    print(f"\nFile not found: {db_path2}")
else:
    conn = sqlite3.connect(db_path2)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print("\nColumns in users table (gameplus.db):")
    for col in columns:
        print(f"{col[1]} - {col[2]}")
    conn.close()
