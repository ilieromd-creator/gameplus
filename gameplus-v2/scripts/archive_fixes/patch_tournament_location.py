import sqlite3
import os

db_path = os.path.join('instance', 'gameplus.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute('ALTER TABLE tournaments ADD COLUMN location_type VARCHAR(20) DEFAULT "online"')
    print("Added location_type to tournaments.")
except sqlite3.OperationalError as e:
    print(f"Error (maybe column exists?): {e}")

conn.commit()
conn.close()
