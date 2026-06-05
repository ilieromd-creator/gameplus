import sqlite3

try:
    conn = sqlite3.connect('instance/gameplus.db')
    cursor = conn.cursor()
    cursor.execute('ALTER TABLE users ADD COLUMN first_name VARCHAR(100) DEFAULT ""')
    cursor.execute('ALTER TABLE users ADD COLUMN last_name VARCHAR(100) DEFAULT ""')
    conn.commit()
    conn.close()
    print("Columns added successfully")
except sqlite3.OperationalError as e:
    print(f"Error: {e}")
    if "duplicate column name" in str(e).lower():
        print("Columns already exist")
