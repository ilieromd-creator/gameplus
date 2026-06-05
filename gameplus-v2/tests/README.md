# Teste API mobile (/api/v1)

Acoperă endpoint-urile noi: Echipe, Organizații, Scrims și Veto live (mașina de stări Bo3).

## Rulare
```bash
pip install pytest
cd gameplus-v2
pytest -v
```

Testele folosesc o bază SQLite temporară (fără să atingă baza reală), dezactivează seed-ul
de date și fac mock la SocketIO (`emit` -> no-op), deci sunt rapide și deterministe.

> Notă: testele au fost scrise și verificate sintactic, dar nu au fost rulate în mediul de
> dezvoltare unde au fost generate (lipseau dependențele Flask). Rulează `pytest -v` local
> pentru a confirma.
