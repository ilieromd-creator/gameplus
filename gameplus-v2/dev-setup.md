Dev setup (Windows)

1. Python environment

- Install Python 3.10+ and add to PATH.
- Create venv:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

2. Playwright (E2E)

```powershell
pip install playwright
playwright install
```

If using Node-based Playwright tests:

```powershell
npm install
npx playwright install
```

3. Node / Frontend

- Install Node 16+ if your project uses NPM for JS tooling.
- Run `npm install` in the repo root if `package.json` exists.

4. Database & migrations

- Ensure environment variables are set (`FLASK_APP`, `FLASK_ENV`, `DATABASE_URL` as needed).
- Apply migrations:

```powershell
flask db upgrade
# or, if you have init_db.py helper
python init_db.py
```

5. Running tests

```powershell
pytest -q
# Playwright E2E
npx playwright test
```

6. Common troubleshooting

- "No such table" → run `flask db upgrade` before starting the server.
- Missing Node/Playwright → install Node & run `npx playwright install`.
- Encoding errors in tests → ensure test files are UTF-8.

7. Useful helpers

- Add `init_db.py` or `helpers/db_migration_check.py` (provided) to automate checks in CI.
- Add `dev-setup.md` entry to repository root so other devs follow the same steps.
