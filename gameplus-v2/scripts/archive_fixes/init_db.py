#!/usr/bin/env python
"""Initialize or migrate the database schema"""
import os
import sys
from sqlalchemy import text
from app import create_app, db

app = create_app('development')

with app.app_context():
    print("Checking database tables...")
    
    # Check what tables exist
    try:
        result = db.session.execute(text('SELECT name FROM sqlite_master WHERE type="table"'))
        tables = [row[0] for row in result]
        print(f"Existing tables: {tables if tables else 'None'}")
    except Exception as e:
        print(f"Error checking tables: {e}")
    
    # Try to run migrations
    print("\nRunning migrations...")
    try:
        from flask_migrate import upgrade
        upgrade()
        print("✓ Migrations applied successfully")
    except Exception as e:
        print(f"Error running migrations: {e}")
        print("\nAttempting to create tables from models...")
        try:
            db.create_all()
            print("✓ Tables created from models")
        except Exception as e2:
            print(f"Error creating tables: {e2}")
    
    # Verify tables now exist
    print("\nVerifying tables...")
    try:
        result = db.session.execute(text('SELECT name FROM sqlite_master WHERE type="table"'))
        tables = [row[0] for row in result]
        print(f"Tables after init: {tables}")
        if tables:
            print("✓ Database initialized successfully!")
            sys.exit(0)
        else:
            print("✗ No tables found - database initialization failed")
            sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
