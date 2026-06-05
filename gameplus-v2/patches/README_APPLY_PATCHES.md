Cum aplici patch-urile în repo Flask

1) Copiază fișierele din acest folder (`patches/`) în rădăcina repo-ului Flask (ex.: C:\path\to\gameplus-v2\patches\).

2) Urmează instrucțiunile din fiecare fișier pentru a le integra:
   - `patch_run_py.txt` -> modificări sugerate pentru `run.py` sau fișierul care pornește aplicația.
   - `patch_app_init_py.txt` -> snippet pentru `app/__init__.py` sau funcția `create_app` (inițializare `Flask-Caching`).
   - `patch_routes_leaderboard.txt` -> exemplu de aplicare `@cache.cached` pe endpoint-ul leaderboard.
   - `requirements_add.txt` -> adaugă liniile în `requirements.txt`.
   - `commands.ps1` -> comenzi copy-paste pentru PowerShell (instalare deps, pornire Redis cu Docker, rulare check migrații).

3) Pas recomandat înainte de pornire:
   - Rulează `python helpers\db_migration_check.py` pentru a verifica dacă DB este la head alembic.
   - Pornește Redis sau setează `REDIS_URL` dacă folosești alt serviciu.

4) După ce aplici patch-urile, pornește serverul și verifică endpoint-urile leaderboard pentru cache.

Dacă vrei, îmi dai calea exactă la repo Flask și le aplic eu direct.
