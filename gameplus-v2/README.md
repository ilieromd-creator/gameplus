# GamePlus v2

Platforma Flask pentru comunitati de gaming/esports: utilizatori, echipe, organizatii, turnee, meciuri, chat, notificari si gamification.

## Setup local

1. Creeaza si activeaza un virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instaleaza dependintele:

```powershell
pip install -r requirements.txt
```

3. Creeaza fisierul `.env` pornind de la `.env.example` si schimba cel putin `SECRET_KEY`.

4. Porneste aplicatia:

```powershell
python run.py
```

Aplicatia ruleaza implicit pe `http://localhost:5000`.

## Configurare

Setari importante prin variabile de mediu:

- `FLASK_CONFIG`: `development` sau `production`
- `SECRET_KEY`: obligatoriu in production
- `DATABASE_URL`: implicit `sqlite:///gameplus.db`
- `PORT`: implicit `5000`
- `AUTO_CREATE_DB`: creeaza tabele automat in development
- `SEED_DEFAULT_DATA`: creeaza achievement-urile implicite daca exista tabela

## Note de productie

- Ruleaza cu `FLASK_CONFIG=production`.
- Seteaza un `SECRET_KEY` lung si privat.
- Seteaza `AUTO_CREATE_DB=false` si foloseste Flask-Migrate/Alembic pentru schema.
- Nu comite `.env`, baze de date locale sau fisiere generate.
