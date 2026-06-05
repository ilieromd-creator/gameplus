import sqlite3
import os
from app import create_app, db

app = create_app()

with app.app_context():
    # Get all SQLAlchemy tables and their columns
    sa_tables = {}
    for table_name, table in db.metadata.tables.items():
        sa_tables[table_name] = [column.name for column in table.columns]

    # Get actual database tables and their columns
    DB_PATH = os.path.join('instance', 'gameplus.db')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table';")
    db_tables = [r[0] for r in c.fetchall()]

    print("--- SCHEMA ANALYSIS ---")
    missing_tables = set(sa_tables.keys()) - set(db_tables)
    if missing_tables:
        print(f"Missing tables in DB: {missing_tables}")
    else:
        print("All tables exist.")

    for table_name in sa_tables:
        if table_name in db_tables:
            c.execute(f"PRAGMA table_info({table_name})")
            db_columns = [row[1] for row in c.fetchall()]
            
            missing_cols = set(sa_tables[table_name]) - set(db_columns)
            if missing_cols:
                print(f"Table '{table_name}' is missing columns: {missing_cols}")

    conn.close()
