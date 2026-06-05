import sqlite3

db_path = '/var/www/gameplus-v2/instance/gameplus.db'
conn = sqlite3.connect(db_path)
c = conn.cursor()

columns = ['banner_frame']

for col in columns:
    try:
        c.execute(f"ALTER TABLE users ADD COLUMN {col} VARCHAR(100)")
        print(f"Added {col}")
    except Exception as e:
        print(f"Skipped {col} - {e}")

conn.commit()
conn.close()
print("Migration complete!")
