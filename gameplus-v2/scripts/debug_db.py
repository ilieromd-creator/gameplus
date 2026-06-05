import sqlite3

db_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\instance\gameplus.db'

conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute("PRAGMA table_info(users)")
print("Users:", [col[1] for col in c.fetchall()])

c.execute("PRAGMA table_info(tournaments)")
print("Tournaments:", [col[1] for col in c.fetchall()])
