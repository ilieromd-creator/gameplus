import sqlite3
conn = sqlite3.connect('/var/www/gameplus-v2/instance/gameplus.db')
tables = [t[0] for t in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("shop_transactions in tables:", "shop_transactions" in tables)
