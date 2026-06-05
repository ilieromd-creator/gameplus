import sqlite3
import traceback

with open("debug.txt", "w") as f:
    try:
        conn = sqlite3.connect('instance/gameplus.db')
        cursor = conn.cursor()
        f.write("Connected to db.\n")
        try:
            cursor.execute('ALTER TABLE users ADD COLUMN first_name VARCHAR(100) DEFAULT ""')
            f.write("Added first_name.\n")
        except Exception as e:
            f.write("first_name error: " + str(e) + "\n")
        
        try:
            cursor.execute('ALTER TABLE users ADD COLUMN last_name VARCHAR(100) DEFAULT ""')
            f.write("Added last_name.\n")
        except Exception as e:
            f.write("last_name error: " + str(e) + "\n")

        conn.commit()
        conn.close()
        f.write("Done.\n")
    except Exception as e:
        f.write(traceback.format_exc())
