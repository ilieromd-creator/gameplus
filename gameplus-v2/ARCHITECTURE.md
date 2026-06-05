# Arhitectura GamePlus v2

GamePlus v2 este platforma supremă de esports din Moldova, oferind o soluție completă pentru turnee, meciuri, clasamente și interacțiune comunitară.

## Componente Principale

Platforma este structurată sub forma unui monolit bazat pe framework-ul web Flask. 

- **Frontend:** Server-side rendered (SSR) folosind Jinja2, Vanilla CSS/JS.
- **Backend:** Flask (Python 3.10+).
- **Bază de date:** SQLite (dezvoltare) folosind SQLAlchemy ca ORM și Alembic pentru migrații.
- **Timp Real / WebSockets:** Flask-SocketIO (pentru notificări live, actualizări meciuri și chat).
- **Sesiuni & Autentificare:** Flask-Login.

## Structura Proiectului

- `app/`: Conține toată logica de aplicație, împărțită pe blueprint-uri (ex. `auth`, `main`, `admin`, `tournaments`, `teams`).
- `app/templates/`: Fișierele Jinja2 HTML.
- `app/static/`: Fișierele CSS, JS, Imagini și Iconițe.
- `app/models.py`: Modelele SQLAlchemy pentru BD.
- `migrations/`: Istoricul migrațiilor Alembic.
- `scripts/`: Fișiere auxiliare.
- `scripts/archive_fixes/`: Scripturi vechi de patch arhivate, pentru referință.
- `instance/`: Găzduiește fișierul `.db` SQLite local (ignorat de git).

## Securitate și CI/CD

- **Parole și Secrete:** Nu există parole hardcodate. Variabilele critice de mediu trebuie introduse într-un fișier `.env` sau transmise direct sistemului host.
- **Pipelines:** GitHub Actions rulează teste automate (`ci.yml`), verificând codul cu Ruff și scanând vulnerabilitățile folosind `pip-audit` și `Bandit`.

## Decizii de Design

1.  **Migrații DB:** Orice adăugare de coloană/tabel se realizează prin **Alembic**, NU prin manipulare directă `c.execute("ALTER TABLE...")`.
2.  **WebSockets:** Platforma necesită `eventlet` sau `gevent` la rularea în producție pentru a suporta funcționalitatea SocketIO.
3.  **UI/UX:** Design-ul folosește carduri premium, accente neon și teme personalizabile salvate în localStorage-ul clientului.
