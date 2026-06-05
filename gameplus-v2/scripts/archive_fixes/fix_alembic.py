import sqlite3

conn = sqlite3.connect('instance/gameplus.db')
cur = conn.cursor()

# Show current version
rows = cur.execute("SELECT * FROM alembic_version").fetchall()
print("Current alembic version:", rows)

# Update to the latest migration (e6c6dfb09f2b)
# This tells alembic "all migrations up to this point are already applied"
cur.execute("UPDATE alembic_version SET version_num='e6c6dfb09f2b'")
conn.commit()

rows = cur.execute("SELECT * FROM alembic_version").fetchall()
print("Updated alembic version:", rows)

# Verify the columns exist
cols = [row[1] for row in cur.execute("PRAGMA table_info(users)")]
print("\nUsers columns:", cols)
print("\nHas 'wins'?", 'wins' in cols)
print("Has 'losses'?", 'losses' in cols)
print("Has 'trophies_count'?", 'trophies_count' in cols)
print("Has 'elo_rating'?", 'elo_rating' in cols)

conn.close()
print("\nDone! Alembic version updated successfully.")
