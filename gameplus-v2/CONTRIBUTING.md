# Ghid de Contribuire pentru GamePlus v2

## Cum să contribui

1. Face fork-ul repository-ului (dacă nu ești colaborator direct).
2. Creează o ramură (branch) pentru modificarea ta: `git checkout -b feature/nume-feature` sau `bugfix/nume-bug`
3. Fă modificările și asigură-te că trec toate testele locale.
4. Fă commit cu mesaj descriptiv (folosește [Conventional Commits](https://www.conventionalcommits.org/))
5. Push la ramura ta și deschide un Pull Request.

## Standarde de Cod

- **Limbaj:** Python 3.10+
- **Formatare:** [Ruff](https://docs.astral.sh/ruff/) (rulează `ruff check .` și `ruff format .`)
- **Linting:** Ruff cu maxim 88 caractere pe linie (vezi `ruff.toml`).
- **Baza de Date:** NU folosi scripturi `.py` cu SQLite brute pentru migrații. Folosește exclusiv **Alembic**: `flask db migrate -m "mesaj"`, urmat de `flask db upgrade`. Toate scripturile vechi au fost arhivate în `scripts/archive_fixes/`.

## Proces de Testare

### Teste unitare
```bash
pytest -v
```

### Teste de integrare (Playwright)
Dacă rulezi frontend tests:
```bash
npm run test:e2e
```

### Verificare de securitate
```bash
pip-audit
bandit -r app/
```

## Proces de Review
1. Ține-te la modificări mici și concentrate (evită PR-uri masive).
2. Asigură-te că noul cod nu introduce vulnerabilități (fără parole hardcodate).
3. Așteaptă cel puțin o aprobare de la un maintainer înainte de merge.
