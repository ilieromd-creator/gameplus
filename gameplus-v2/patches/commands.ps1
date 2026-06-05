# PowerShell helper commands

# Create and activate venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
pip install Flask-Caching redis

# Run Redis via Docker (Windows)
docker run -p 6379:6379 -d redis:7

# Run migration check
python helpers\db_migration_check.py

# Start Flask (example)
set FLASK_APP=run.py
flask run

# Notes: if flask run fails because of migrations mismatch, run:
# flask db upgrade
# or inspect helpers/db_migration_check.py output
