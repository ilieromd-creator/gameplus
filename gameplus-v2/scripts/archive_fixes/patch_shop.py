import sqlite3

def add_columns():
    conn = sqlite3.connect('instance/gameplus.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN coins INTEGER DEFAULT 0")
        print("Added coins column")
    except sqlite3.OperationalError as e:
        print(f"coins column might already exist: {e}")

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN purchased_items TEXT DEFAULT '[]'")
        print("Added purchased_items column")
    except sqlite3.OperationalError as e:
        print(f"purchased_items column might already exist: {e}")

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN profile_color VARCHAR(50) DEFAULT ''")
        print("Added profile_color column")
    except sqlite3.OperationalError as e:
        print(f"profile_color column might already exist: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    add_columns()
