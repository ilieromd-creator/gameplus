import sqlite3
import os

db_path = os.path.join('instance', 'gameplus.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute('ALTER TABLE tournaments ADD COLUMN currency VARCHAR(10) DEFAULT "MDL"')
    print("Added currency to tournaments.")
except sqlite3.OperationalError as e:
    print(f"Error: {e}")

conn.commit()
conn.close()
