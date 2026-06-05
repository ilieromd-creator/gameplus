# Modificări aplicate — GamePlus v2

Acest document rezumă toate modificările făcute în această sesiune de lucru.

## ⚠️ Înainte de a folosi acest proiect

1. **Fă backup** la versiunea ta curentă înainte de a înlocui fișierele.
2. **Copiază-ți `.env`-ul** vechi în acest folder — l-am exclus intenționat din ZIP ca să nu-ți expun secretele. Proiectul NU va porni fără el.
3. Rulează `pip install -r requirements.txt` (în caz că ai instalat ceva nou).
4. Testează local cu `python run.py` înainte de a urca pe server.

---

## 1. Bug fix: coloana `group_name` lipsă

**Problema:** Pagina de profil crăpa cu `OperationalError: no such column: tournament_participants.group_name`. Cauza reală: o bifurcație în lanțul de migrări Alembic (două migrări cu același `down_revision`).

**Fișiere:**
- `fix_group_name_bug.py` (NOU, în rădăcină) — script standalone care adaugă coloanele lipsă direct în DB.
- `migrations/versions/f1a2b3c4d5e6_merge_recruitment_branch.py` (NOU) — migrare de tip merge care unifică ramurile.

**Cum aplici:**
```bash
python fix_group_name_bug.py    # fix imediat
flask db upgrade                # repară lanțul Alembic pe termen lung
```

---

## 2. Securitate: Open Redirect la login

**Problema:** Parametrul `?next=` de la login nu era validat — permitea redirect către site-uri externe de phishing.

**Fișier modificat:** `app/auth/routes.py`
- Adăugată funcția `is_safe_url()` care verifică dacă URL-ul aparține aceluiași host.
- Redirect-ul de la login validează acum `next` înainte de a-l folosi.

---

## 3. Securitate: protecție CSRF

**Problema:** Un formular (contact sponsori) nu avea token CSRF.

**Fișier modificat:** `app/templates/contacte.html`
- Adăugat `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`.

Notă: restul formularelor erau deja protejate (CSRFProtect activ + injectare automată prin base.html).

---

## 4. Error handling la operațiunile DB

**Problema:** 108 apeluri `db.session.commit()` în proiect, dar doar 27 protejate. Orice eroare DB neprinsă putea lăsa date parțiale sau crăpa silențios.

**Fișier modificat:** `app/main/routes.py`
- Adăugată funcția helper `_db_commit(context)` care face commit cu try/except + rollback + logging.
- 17 locuri protejate cu acest pattern.
- Bonus: `send_challenge` și `add_friend` aveau commit-uri multiple — grupate în operații atomice.

**Pattern de urmat în restul proiectului:**
```python
if not _db_commit('descriere operatiune'):
    flash('Eroare la salvare. Încearcă din nou.', 'danger')
    return redirect(...)
```

---

## 5. Optimizare: `check_daily_reward`

**Problema:** Funcția rula la FIECARE request HTML și verifica DB-ul de fiecare dată.

**Fișier modificat:** `app/main/routes.py`
- Adăugat un guard bazat pe Flask session (in-memory): dacă recompensa zilei a fost deja acordată, funcția iese imediat fără niciun query DB.
- DB-ul e atins acum o singură dată pe zi per utilizator, în loc de zeci/sute de ori.

---

## 6. Securitate: DEBUG=True eliminat din producție

**Problema:** `create_app()` ignora `FLASK_CONFIG` din `.env` (primea mereu development), iar `run.py` forța `debug=True` hardcodat. Rezultat: serverul live rula cu debug activat — expunea stack trace-uri și permitea execuție de cod.

**Fișiere modificate:**
- `app/__init__.py` — `create_app()` citește acum `FLASK_CONFIG` din environment.
- `run.py` — respectă `DEBUG` din config în loc să-l forțeze.
- `requirements.txt` — adăugat `eventlet` (necesar pentru gunicorn + SocketIO).
- `start_production.sh` (NOU) — script de pornire în producție cu gunicorn.

**Cum aplici:**
- Local: `python run.py` (debug rămâne pornit pentru testare).
- Producție: adaugă `FLASK_CONFIG=production` în `.env`, apoi `./start_production.sh`.

---

## 7. Securitate: rate limiting (Flask-Limiter)

**Problema:** Niciun fel de protecție brute-force pe login/register. Un bot putea încerca mii de parole.

**Fișiere modificate:**
- `app/__init__.py` — inițializare `limiter` (Redis storage când e disponibil) + handler prietenos pentru 429.
- `app/auth/routes.py` — limite pe rutele de auth.
- `requirements.txt` — adăugat `Flask-Limiter==3.8.0`.

**Limite aplicate (doar pe POST, nu pe afișarea paginii):**
- `/auth/login`: 10/minut, 30/oră
- `/auth/register`: 5/minut, 20/oră
- `/auth/discord/login`: 15/minut

Când limita e depășită, utilizatorul vede un mesaj flash prietenos (sau JSON pe rutele /api).

---

## 8. Performanță: indexuri DB

**Problema:** Doar 4 coloane indexate din 50+ foreign keys. Query-uri lente pe măsură ce baza crește (scanare completă în loc de lookup prin index).

**Fișiere modificate:**
- `app/models.py` — toate cele 50 de foreign keys + `discord_id` au acum `index=True` (acoperă instalările noi via `db.create_all()`).
- `migrations/versions/a7b8c9d0e1f2_add_performance_indexes.py` (NOU) — migrare idempotentă care adaugă indexurile pe DB-ul existent.

**Cum aplici pe DB-ul existent:**
```bash
flask db upgrade
```
Migrarea e idempotentă (sare peste indexuri existente) și non-destructivă.

Coloanele cu cel mai mare impact: `tournament_id` (filtrată 26x), `user_id` (25x), `team_id` (14x), `match_id` (12x).

---

## 9. Calitate: 12 blocuri `except:` goale reparate

**Problema:** Bare `except:` prinde absolut tot (inclusiv KeyboardInterrupt, SystemExit) și ascunde bug-uri reale.

**Fișiere modificate:** `app/admin/routes.py`, `app/auth/routes.py`, `app/__init__.py`, `app/api/routes.py`, `app/tournaments/routes.py`, `app/shop/routes.py`, `app/main/routes.py`.

Fiecare bare except a fost înlocuit cu unul specific:
- Parsări JSON → `except (json.JSONDecodeError, TypeError, ValueError)`
- Operații pe fișiere → `except (json.JSONDecodeError, OSError)` sau `except OSError`
- Query DB → `except Exception`

---

## 10. Bug fix: achievement duplicat

**Problema:** "Colectionar de Inimi" apărea de două ori (o dată fără diacritice, o dată cu).

**Fișier modificat:** `app/main/utils.py`
- Eliminat duplicatul fără diacritice. Am păstrat varianta cu diacritice ("Colecționar de Inimi") fiindcă aceasta e folosită în `grant_achievement` din `tournaments/routes.py`.

---

## 11. Feature: notificări automate la turnee

**Problema:** Participanții nu primeau notificări când se finaliza un meci sau avansau în bracket.

**Fișier modificat:** `app/tournaments/routes.py`
- La finalizarea unui meci, fiecare participant primește notificare (câștigătorii: "Ai câștigat meciul!"; ceilalți: "Rezultat înregistrat").
- La avansarea în runda următoare, câștigătorii primesc notificare "Ai avansat în turneu!".
- Notificările se trimit doar la prima finalizare (`was_finished` guard) ca să nu spameze la corecții de scor.

---

## 12. Refactorizare: funcția `profile()`

**Problema:** Funcția avea 262 de linii — greu de citit, testat și întreținut.

**Fișier modificat:** `app/main/routes.py`

Logica a fost spartă în 7 funcții helper, fiecare cu o singură responsabilitate:
- `_get_profile_friends(user)` — lista de prieteni
- `_assign_online_statuses(user, friends)` — status online (simulat determinist)
- `_get_relationship_state(user, friends)` — relația vizitator ↔ profil
- `_compute_dynamic_record(all_finished, user, team_ids)` — wins/losses reale
- `_compute_streak(finished_matches, user, team_ids)` — seria de victorii/înfrângeri
- `_compute_rival(finished_matches, user)` — adversarul cel mai jucat
- `_build_activity_heatmap(user, matches_query)` — heatmap stil GitHub

`profile()` a scăzut de la 262 la ~102 linii. Comportamentul e identic — cei 33 de parametri pasați la template sunt neschimbați, iar logica de calcul a fost verificată izolat.

---

## 13. Feature: roster 4+2, înscriere și bracket Battle Royale

**Ce s-a construit:**

**Roster strict 4+2** (`app/models.py`)
- Constante `MAX_STARTERS=4`, `MAX_SUBS=2` pe modelul Team.
- Funcții helper: `starters()`, `subs()`, `can_add_starter()`, `can_add_sub()`, `has_full_lineup()`.
- Rolurile standardizate: `leader`, `captain`, `player`, `sub`, `coach` (erau inconsistente între engleză și română).

**Logica de echipă** (`app/teams/routes.py`)
- La acceptarea invitației, membrul intră automat ca titular (dacă e loc) sau rezervă.
- `change_role` verifică limitele 4+2 înainte de promovare.
- `invite_member` blochează invitațiile când roster-ul e plin.
- Toate commit-urile protejate cu `_team_commit`.

**Pagina echipei** (`app/templates/teams/detail.html`)
- Roster afișat în două secțiuni: Titulari (cu contor X/4) și Rezerve (X/2).
- Sloturi goale afișate vizual cu linie punctată.

**Înscriere în turneu** (`app/tournaments/routes.py`)
- Verificare: echipa trebuie să aibă minim 4 titulari pentru a se înscrie.

**Bracket Battle Royale** (`app/tournaments/routes.py`)
- Sistemul de puncte PUBG 2023 era deja implementat (10/6/5/4/3/2/1/1 + 1/kill).
- Sortare aliniată la regula oficială: total puncte → WWCD → kills.
- Commit-uri BR protejate cu `_br_commit`.

**Migrare** (`b8c9d0e1f2a3_normalize_team_roles.py`)
- Normalizează rolurile vechi românești la valorile standard pe DB-ul existent.

---

## 14. Feature: formular dedicat PUBG Mobile (Battle Royale)

**Ce s-a construit:**

**Formular dedicat** (`app/templates/tournaments/forms/pubg_mobile.html`)
- Era un duplicat al formularului PUBG generic; acum e specific PUBG Mobile.
- Box informativ cu regulile fixe (roster 4+2, lobby 16, sistem de puncte 10/6/5/4/3/2/1/1, departajări).
- Bracket forțat pe Battle Royale (câmp hidden — utilizatorul nu mai poate alege alt sistem).
- Hărți reale PUBG Mobile: Erangel, Miramar, Sanhok, Vikendi, Livik, Rondo.
- Selector "Meciuri per Lobby" (best_of): 4/6/8/12.
- Nr. echipe pe lobby-uri: 16/32/48/64.
- Regiuni relevante (Moldova, Europa, EECA, Global).

**Ruta** (`app/tournaments/routes.py`)
- `create_game` forțează `format='battle_royale'` și `platform='mobile'` pentru `pubg_mobile`.

**Generarea meciurilor** (`app/models.py`)
- `generate_br_groups` respectă acum numărul de meciuri ales (best_of) în loc de 3 hardcodat.
- Împarte echipele în lobby-uri de max 16 (standard PUBG): 16→1 lobby, 64→4 lobby-uri.

---

## 15. Feature: formular dedicat CS2 (bracket cu semifinale & finală)

**Ce s-a construit:**

**Formular dedicat** (`app/templates/tournaments/forms/cs2.html` — NOU)
- Accent vizual portocaliu CS2 (#f5a623).
- Box informativ cu regulile CS2 (roster 5+1, MR12, veto Bo1/Bo3, FPP).
- Selector vizual de bracket (card-uri): Single Elimination / Grupe+Knockout / Double Elimination.
- Map pool Active Duty 2026: Mirage, Inferno, Nuke, Dust II, Ancient, Overpass, Anubis (Train eliminat, Anubis revenit — actualizat ian. 2026).
- Selector format meci: Bo1 / Bo3 / Bo5.
- Perspectivă fixată pe FPP (câmp hidden).

**Bracket-ul (deja existent, confirmat funcțional)**
- Etichetare automată a rundelor: Runda X → 🥈 Semifinale (cyan) → 🥇 Finală (auriu).
- Avansarea câștigătorilor în runda următoare e automată (logica din _do_update_score).
- best_of (Bo3/Bo5) → formularul de scor cere scor per hartă.

Spre deosebire de PUBG Mobile (Battle Royale forțat), CS2 păstrează formatul ales de organizator — `create_game` forțează BR doar pentru pubg/pubg_mobile.

---

## 16. Feature: sistem de veto interactiv de hărți (live, SocketIO)

**Ce s-a construit — veto pick/ban live, stil platformele profesioniste de CS2:**

**Model nou** (`app/models.py`)
- `MapVeto` — stochează fiecare acțiune (ban/pick/decider) cu ordinea (step) și echipa.
- Metode pe Match: `veto_state()`, `veto_current_team_id()`, `veto_available_maps()`, etc.
- Secvența Bo3 standard: Ban-Ban-Pick-Pick-Ban-Ban → harta rămasă = decider (automat).

**Rute** (`app/tournaments/routes.py`)
- `/meci/<id>/veto` — pagina de veto interactiv.
- `/meci/<id>/veto/actiune` — procesează o acțiune, validează permisiuni + rândul, emite SocketIO.
- Doar căpitanii (rol leader/captain) pot da ban/pick; adminul poate prelua.

**Live prin SocketIO** (`app/chat_events.py`)
- Handler `joinVeto` — utilizatorii intră în camera meciului.
- Acțiunile se propagă instant la toți prin event-ul `vetoUpdate`.

**Pagina de veto** (`app/templates/tournaments/veto.html` — NOU)
- Grid de hărți cu stări vizuale: disponibilă / BANNED (gri) / PICKED (verde) / DECIDER (auriu).
- Bară de status care arată al cui e rândul și ce acțiune urmează.
- Istoric live al pașilor.
- Highlight pe echipa activă.

**Buton** în `match_detail.html` — apare pentru meciuri pe echipe cu map pool, neîncheiate.

**Migrare** (`c9d0e1f2a3b4_add_map_vetos.py`) — tabelul map_vetos.

Logica de veto a fost testată izolat: secvența Bo3 corectă, deciderul calculat automat (Mirage + Inferno + decider Nuke într-un test cu 7 hărți).

---

## 17. Feature: creare echipă în 2 pași cu roster per joc

**Ce s-a construit:**

**Roster per joc** (`app/games_config.py`)
- Fiecare joc are acum `starters` și `subs`: CS2/Valorant/Dota2/LoL = 5+1, PUBG/PUBG Mobile = 4+2, EA FC/Fortnite/eFootball = 1+0, Apex/Rocket League = 3+1, Brawl Stars = 3+2.
- Funcție `get_roster_limits(game_key)` cu fallback (5,1).

**Model Team** (`app/models.py`)
- `MAX_STARTERS`/`MAX_SUBS` nu mai sunt constante fixe (erau 4+2 hardcodat) — sunt acum proprietăți care citesc din config per joc.
- Toate verificările (can_add_starter, has_full_lineup) se adaptează automat la jocul echipei.

**Formular în 2 pași** (`app/templates/teams/create.html`)
- Pasul 1: alegi jocul din card-uri vizuale (cu badge roster: "5+1", "4+2", "1v1").
- Pasul 2: formularul apare cu un preview vizual al roster-ului (sloturi pentru titulari + rezerve, fondatorul marcat cu coroană).
- Stepper animat între pași, buton înapoi.

**Ruta** (`app/teams/routes.py`)
- Validează că jocul e din lista GAMES.
- Commit protejat cu _team_commit.

Efect: o echipă CS2 va cere 5 titulari la înscriere, una PUBG Mobile doar 4, una EA FC doar 1 — totul derivat din config, fără cod hardcodat.

---

## 18. Feature: timer per acțiune la veto (30s + auto-ban)

**Ce s-a construit — completează sistemul de veto:**

**Endpoint timeout** (`app/tournaments/routes.py`)
- `/meci/<id>/veto/timeout` — banează/alege automat prima hartă disponibilă când timpul expiră.
- Idempotent: dacă altcineva a acționat între timp, întoarce starea curentă fără efect.
- Calculează deciderul automat dacă timeout-ul a încheiat veto-ul.

**UI timer** (`app/templates/tournaments/veto.html`)
- Countdown de 30 secunde per acțiune, afișat în bara de status.
- Devine roșu și pulsează în ultimele 10 secunde (stare urgentă).
- Se repornește automat la fiecare pas nou, se oprește la finalul veto-ului.
- Doar clientul a cărui echipă e la rând (sau adminul) declanșează timeout-ul pe server — ceilalți primesc rezultatul prin SocketIO, evitând acțiuni duplicate.

Logica testată izolat: 6 pași prin timeout respectă secvența Bo3, idempotența funcționează, deciderul corect.

---

## 19. Admin Panel: audit log, paginare, căutare, dashboard bogat, moderare

**Ce s-a construit — 4 îmbunătățiri majore la panoul de administrare:**

**Audit log (jurnal acțiuni)** — `app/models.py`, `app/admin/routes.py`
- Model nou `AdminLog` — înregistrează cine (admin) a făcut ce acțiune (ban, GP, delete, verify, etc.).
- Funcția `log_admin_action()` — 13 acțiuni sunt acum logate automat.
- Pagină nouă `/admin/audit-log` cu filtrare pe tip acțiune + paginare (40/pagină).
- Link "Jurnal Acțiuni" adăugat în meniul admin.
- Migrare: `d0e1f2a3b4c5_add_admin_logs.py`.

**Error handling** — `app/admin/routes.py`
- Funcția `_admin_commit()` (try/except + rollback + logging).
- Toate cele 13 commit-uri din admin sunt acum protejate.

**Paginare + căutare + filtrare** — `app/admin/routes.py`, `users.html`, `tournaments.html`
- `list_users`: paginare 25/pagină, căutare după nume/email, filtre (toți/admini/banați).
- `list_tournaments`: paginare 20/pagină, căutare după nume.
- Controale de paginare și bare de căutare în template-uri.

**Dashboard bogat** — `app/admin/routes.py`, `dashboard.html`
- Al doilea rând de statistici: online acum, useri noi azi, turnee active, meciuri LIVE, rapoarte noi (cu link), useri banați.
- Top 5 jocuri după numărul de turnee.
- Ultimele acțiuni admin afișate.

**Moderare rapoarte îmbunătățită** — `app/admin/routes.py`, `reports.html`
- Tab-uri de filtrare pe status (în așteptare/rezolvate/respinse/toate) cu contoare.
- Acțiune nouă "Respinge" (dismiss) lângă "Rezolvă".

---

## 20. Admin Panel: management turnee extins

**Ce s-a construit:**

**Pagină de management turneu** (`app/templates/admin/manage_tournament.html` — NOU)
- Centru de control per turneu, accesibil din lista de turnee (buton nou cu iconița sliders).
- Card cu informații (joc, format, participanți, meciuri, premii) + link la editare completă.
- Control de status cu dropdown.
- Listă completă de participanți cu opțiune de eliminare.

**Rute noi** (`app/admin/routes.py`)
- `change_tournament_status` — schimbă statusul (registration/ongoing/finished/cancelled). La anulare, notifică automat TOȚI participanții (membri echipe + jucători solo).
- `manage_tournament` — pagina de management.
- `remove_participant` — elimină un participant din turneu, cu notificare și log.
- Constantă `TOURNAMENT_STATUSES` cu cele 4 statusuri valide.

Toate acțiunile sunt logate în audit log și au commit protejat.

Logica testată izolat: validarea statusului (respinge valori invalide) și colectarea userilor pentru notificare la anulare (1 echipă de 4 + 2 solo = 6 notificați).

---

## 21. Admin Panel: pagină de detaliu utilizator

**Ce s-a construit:**

**Pagină de detaliu user** (`app/templates/admin/user_detail.html` — NOU)
- Accesibilă din lista de useri (buton nou cu iconița user-gear).
- Header cu avatar, badge-uri (ADMIN/BANAT), email, dată înregistrare, ID, status Discord.
- 6 statistici rapide: nivel, GP, victorii, înfrângeri, win rate, ELO.
- Panou de acțiuni moderare (toate într-un loc): ban/deban, promovare/revocare admin, ajustare GP, schimbare parolă.
- Istoric de moderare al userului (din audit log — toate acțiunile care l-au vizat).
- Echipele userului, turneele la care participă, rapoartele făcute.

**Rută nouă** (`app/admin/routes.py`)
- `user_detail` — adună profil, echipe, turnee, rapoarte, istoric moderare.
- Helper `_user_action_redirect` — acțiunile (ban, admin, GP, parolă) redirecționează înapoi la pagina de detaliu când sunt apelate de acolo (câmp ascuns `return_to=detail`), altfel la listă.

Protecțiile existente sunt păstrate: nu te poți bana singur, nu poți bana un admin, win_rate calculat corect (testat: 10W/5L=67%, edge cases incluse).

---

## 23. Profil: performanță, statistici per joc, comparație, card, refactorizare

**Ce s-a construit — 5 îmbunătățiri la zona de Profil:**

**Performanță** (`app/main/routes.py`)
- Profilul nu mai recalcula wins/losses din TOATE meciurile + scria în DB la FIECARE vizită.
- Acum: verificare ieftină cu count(); recalculare completă + scriere DOAR dacă apare divergență (meci editat/șters).

**Statistici per joc** (`app/main/routes.py`, `profile.html`)
- Funcție `_compute_per_game_stats` — grupează W/L/win rate pe fiecare joc.
- Secțiune vizuală nouă pe profil: card per joc cu bară W/L și win rate colorat.

**Comparație head-to-head** (`app/main/routes.py`, `compare_players.html` — NOU)
- Rută `/compara/<u1>/<u2>` — compară doi jucători side-by-side.
- Helper `_player_summary`. Întâlniri directe (cine a câștigat), comparație win rate/victorii/trofee/nivel/ELO.
- Buton "Compară" pe profilul altui jucător.

**Card partajabil** (`app/main/routes.py`, `profile_card.html` — NOU)
- Rută `/card/<username>` — card stil FIFA cu rating OVR, statistici, joc favorit.
- Descărcare ca imagine PNG (html2canvas) + copiere link pentru social media.
- Buton "Card Jucător" pe profilul propriu.

**Refactorizare template** (`profile.html` 1116 → 674 linii)
- CSS extras în `profile/_styles.html` (364 linii).
- Modale extrase în `profile/_modals.html` (55 linii).
- Blocurile Jinja (title/content/extra_js) păstrate corect; eliminat un Invite Modal duplicat orfan din original.

Toate testate izolat (per-game stats: CS2 2W/1L=67%) și prin randare completă a template-ului (balanță div 141/141).

---

## 24. Profil: heatmap real, achievements noi, badge-uri dinamice, grafic ELO

**Ce s-a construit — 5 îmbunătățiri la zona de Profil:**

**Heatmap reparat** (`profile.html`)
- BUG: heatmap-ul afișa date FALSE (Math.sin pe lungimea numelui), ignorând funcția `_build_activity_heatmap` care calcula activitatea reală.
- Acum: randat din `heatmap_days` reale (meciuri + activități), cu tooltip pe fiecare zi (data + nr. activități).
- Scriptul JS fals eliminat complet.

**Achievements noi** (`utils.py`, `tournaments/routes.py`)
- Adăugate 5 realizări: În Formă (5 victorii la rând), De Neoprit (10 la rând), Maestru (50 meciuri), Legendă (100 meciuri), Dublu Campion (3 turnee).
- Logică de acordare la finalul meciului (pe baza streak-ului și numărului de meciuri).
- Sistemul de achievements era deja funcțional (seed la pornire + grant_achievement); doar l-am extins.

**Badge-uri dinamice** (`main/routes.py`, `profile.html`)
- Funcție `_compute_dynamic_badges` — badge-uri derivate live din performanță: În formă, Pe val, Legendă/Veteran/Experimentat, Multi-campion/Campion, Dominator/Constant.
- Afișate în header-ul profilului, lângă numele jucătorului.

**Grafic evoluție ELO** (`main/routes.py`, `profile.html`)
- Funcție `_compute_rating_history` — reconstituie ELO retrospectiv pe ultimele 15 meciuri.
- Grafic SVG de linie în tab-ul Meciuri, cu delta colorată (verde/roșu).

Toate testate izolat + randare completă a template-ului (balanță div 148/148, toate secțiunile confirmate în output).

---

## 25. Profil: editare extinsă (oraș + validare bio)

**Ce s-a construit:**

**Câmp Oraș (city)** — exista în modelul User dar lipsea complet din formular și din ambele rute de editare.
- Adăugat în `edit_profile.html` lângă Țară (rând cu 2 coloane).
- Procesat în `edit_profile` ȘI `admin_edit_profile` (cu trim + limită 100 caractere).
- Afișat pe profil lângă numele complet, cu iconiță de locație.

**Validare bio** (`main/routes.py`, `edit_profile.html`)
- Bio limitat la 500 caractere (era `db.Text` nelimitat → risc de abuz).
- `maxlength="500"` în HTML + truncare server-side ca plasă de siguranță.
- Contor de caractere live ("X/500") lângă label.

**Validare lungimi** — first_name/last_name limitate la 100 caractere (truncare server-side) în ambele rute.

Testat izolat: trim corect, truncare la limite (bio 600→500, city 150→100), gestionare valori goale. Randare template validă (balanță div 55/55 edit, 148/148 profil).

---

## 26. Shop: redesign pagina de categorii

**Ce s-a construit:**

**Pagina de categorii redesenată complet** (`shop/index.html`)
- Design vechi: carduri identice, toate cyan, fără informații utile.
- Design nou: layout bento (primul card mare/featured), fiecare categorie cu identitatea ei de culoare (insigne=auriu, culori=roz, fonturi=mov, animații=magenta, rame=verde, bannere=albastru).
- Fiecare card arată: nr. articole, prețul de pornire, câte deții deja (badge "2/5 deținute").
- Hero header cu gradient, titlu mare, balanța GP stilizată.
- Secțiune "Cosmetice active" cu chip-uri de dezactivare (înlocuiește vechile butoane).
- Responsive (3 coloane → 2 → 1).

**Ruta `index` îmbogățită** (`shop/routes.py`)
- Calculează per categorie: nr. articole, preț minim, culoare, câte deține userul.
- Folosește SHOP_ITEMS + purchased_items pentru date reale.

Testat prin randare completă: culorile per categorie, metadatele, badge-ul "deținute", featured doar pe primul card (8 categorii: 1 featured + 7 normale), echipament activ.

---

## 27. Shop: redesign pagina de categorie + refactorizare

**Ce s-a construit:**

**Bug reparat (introdus în secțiunea 26)** — în ruta `index`, `purchased_items` era tratat ca listă (`or []`), dar e `db.Text` (string JSON). Reparat cu `json.loads` ca în restul codului — altfel badge-urile "deținute" ar fi fost greșite.

**Pagina de categorie redesenată** (`shop/category.html`)
- Design potrivit cu noua pagină de categorii: header cu culoarea categoriei, balanță stilizată, carduri cu culoarea fiecărui articol.
- Stări clare: Echipat / Echipează / Cumpără / Fonduri insuficiente.
- Card "deținut" cu border verde + flag "Echipat".

**Refactorizare majoră** — logica butonului "Echipează" era DUPLICATĂ de 7 ori (o ramură per tip de articol), aproape identică. Colapsată într-una singură folosind `current_user|attr(item.type)` (numele câmpului User = item.type pentru toate tipurile). Template redus 135 → 116 linii, mult mai ușor de întreținut.

**`CAT_COLORS` la nivel de modul** (`shop/routes.py`) — harta de culori mutată din funcția index la nivel de modul, folosită de ambele rute (index + category).

Testat prin randare: `|attr` accesează corect câmpul pentru toate cele 7 tipuri, stările Echipat/Echipează/Cumpără/Fonduri insuficiente corecte, culorile per articol + categorie aplicate.

---

## 28. Shop: protejarea commit-urilor + refactorizare equip/unequip

**Ce s-a construit:**

**Helper `_shop_commit`** (`shop/routes.py`) — același pattern ca `_db_commit`/`_admin_commit`: try/commit, la eroare rollback + log, returnează True/False.

**Toate cele 16 commit-uri protejate** — înainte: 16 commit-uri, doar 3 cu try/except. Acum toate trec prin `_shop_commit`:
- `buy` — cel mai critic (bani). La eșec: rollback → banii NU se scad, mesaj clar "Punctele nu au fost retrase". Atomicitate garantată.
- `equip` — cele 7 ramuri per tip colapsate în una (`setattr(current_user, item['type'], item['value'])`) + commit protejat.
- 7 rute `unequip_*` — fiecare protejată.
- `unequip_item_action` — ramurile colapsate (`setattr(..., '')`) + commit protejat.

**Beneficiu:** dacă DB-ul eșuează la o tranzacție, userul nu mai rămâne cu stare inconsistentă (bani scăzuți dar articol neacordat) și vede un mesaj de eroare clar în loc de un fals "succes".

Testat izolat: `_shop_commit` succes→True, eșec→rollback+False. Scenariu de cumpărare cu commit eșuat verificat (banii nu se scad).

---

## 29. Shop: model de tranzacții + istoric achiziții

**Ce s-a construit:**

**Model nou `ShopTransaction`** (`models.py`) — tabel `shop_transactions` cu: user_id, item_id, item_name, item_type, price, created_at. Plus `time_ago()` și relația `user.shop_transactions`.

**Migrare Alembic** (`e1f2a3b4c5d6_add_shop_transactions.py`)
- Capul real al lanțului era `d0e1f2a3b4c5` (admin_logs) — celelalte "capete" aparente erau unite de merge-ul `f1a2b3c4d5e6`.
- Noua migrare se leagă de `d0e1f2a3b4c5`, lăsând un singur cap curat.
- Indexuri pe user_id și created_at.

**Înregistrare la cumpărare** (`shop/routes.py`)
- În ruta `buy`, se creează un `ShopTransaction` ÎNAINTE de commit — în aceeași tranzacție DB ca scăderea banilor. Dacă commit-ul eșuează, nici tranzacția nu se salvează (atomicitate).

**Pagină de istoric** (`shop/history.html` — NOU, rută `/istoric`)
- Lista achizițiilor userului (nume, dată, preț), cu total cheltuit.
- Stare goală prietenoasă pentru cei fără achiziții.
- Link (iconiță receipt) în hero-ul magazinului.

**Beneficiu:** acum se poate răspunde la „cât a cheltuit userul X?" și „ce s-a vândut?", imposibil înainte (totul era doar o listă de ID-uri în purchased_items).

Testat: randare istoric (cu date + gol), atomicitate confirmată (tranzacția adăugată înainte de commit), lanț de migrări cu un singur cap.

**⚠️ Necesită `flask db upgrade`** pentru tabelul `shop_transactions`.

---

## 30. Admin: statistici de vânzări

**Ce s-a construit:**

**Pagină de statistici vânzări** (`admin/sales_stats.html` — NOU, rută `/admin/vanzari`)
- Folosește datele din `ShopTransaction` (modelul de la secțiunea 29).
- 5 statistici sumare: GP total încasat, nr. vânzări, GP azi, vânzări 7 zile, medie/vânzare.
- Grafic cu bare: venit pe ultimele 7 zile.
- Top 10 articole vândute (număr + venit).
- Vânzări pe categorie (cu bare de proporție).
- Tabel cu ultimele 15 tranzacții (user + articol + preț + când), cu link la detaliu user.

**Rută `sales_stats`** (`admin/routes.py`)
- Agregări SQL (func.sum, func.count, group_by) pentru toate metricile.
- Join cu User pentru tranzacțiile recente.

**Link în meniul admin** (`admin/layout.html`) — "Vânzări" (iconiță chart-line) între Rapoarte și Jurnal.

Testat prin randare completă: toate metricile, graficul cu înălțimi corecte (3000/5000*120=72px), top articole, categorii, tranzacții recente.

---

## 31. Scrims: protejare, programare, anulare, filtrare, redesign

**Ce s-a construit — toată zona Scrims modernizată:**

**Backend** (`scrims/routes.py` rescris)
- Helper `_scrim_commit` — cele 2 commit-uri neprotejate acum protejate (rollback la eroare).
- `create` — acceptă `time_scheduled` (din `<input datetime-local>`, parsat cu fromisoformat). Câmpul exista în model dar era nefolosit.
- `accept` — protejat + verifică că scrim-ul e încă 'open'.
- `cancel` (NOU) — anulare scrim de către proprietar sau admin; notifică echipa care acceptase. Commit protejat.
- `index` — filtrare după joc + nivel (query string), secțiune "scrims-urile mele" (postate/acceptate de echipele mele), listă de niveluri distincte pentru dropdown.

**Redesign** (`scrims/index.html` 102 → 224 linii)
- Design potrivit cu noul Shop: hero cu gradient, carduri cu culoarea jocului, glow, hover.
- Secțiune "Scrims-urile mele" cu status (Deschis/Acceptat) și buton de anulare.
- Filtre după joc și nivel (auto-submit).
- Programare afișată pe card ("15 Jun, 18:30" sau "Flexibil").
- Modal de postare cu câmp dată/oră.
- Stare goală diferențiată (cu/fără filtre active).
- **Bug reparat:** numele jocului se afișa ca dict Python (`games.get(scrim.game, scrim.game)`); acum folosește `.name` corect.

Testat: backend (parsare dată, permisiuni anulare, filtrare) + randare completă (toate secțiunile, status, programare, culori per joc).

**⚠️ NU necesită migrare** — `time_scheduled` exista deja în model.

---

## 32. Turnee: protejare commit-uri, round robin real, refactorizare scor

**Ce s-a construit — 3 din 4 probleme din analiza turneelor:**

**Protejare commit-uri** (`tournaments/routes.py`)
- Existau 13 commit-uri directe vs 6 protejate. Acum TOATE (18) trec prin `_br_commit` (helper care exista deja dar nu era folosit peste tot).
- Acoperite: înscriere solo/echipă, creare, editare, chat, vot, raport, staff, scor (parțial + final), scor BR.
- Singurul `db.session.commit()` direct rămas e în interiorul helper-ului.

**Round robin REAL** (`models.py`)
- Înainte: `double_elimination`, `swiss`, `round_robin` erau anunțate dar cădeau toate pe single elimination (minteau utilizatorul).
- Acum `round_robin` e implementat complet: `generate_round_robin` (metoda cercului — fiecare joacă cu fiecare exact o dată, C(n,2) meciuri pe runde) + `get_round_robin_standings` (clasament după victorii).
- Testat: n=4→6 meciuri, n=8→28, fiecare pereche exact o dată, clasament corect.
- **Transparență:** `double_elimination` și `swiss` marcate „(în curând)" și dezactivate în formulare (create.html, generic.html, cs2.html) — nu mai induc în eroare. Necesită bracket de perdanți + migrare = proiect separat.

**Refactorizare funcție scor** (`tournaments/routes.py`)
- `_do_update_score` (~378 linii) — extras blocul de plată pariuri în helper `_resolve_match_bets(m, win_id)` (plătește câștigătorii 2x, notifică, marchează rezolvat).
- Logica delicată de avansare în bracket lăsată intactă (risc prea mare de stricat).

**Rămas pentru o sesiune dedicată:** refactorizarea template-urilor uriașe (bracket.html 854 linii, detail.html 840 linii) — riscantă, merită atenție separată.

Testat: round robin (generare + clasament izolat), toate commit-urile protejate, helper extras fără referințe orfane.

**⚠️ NU necesită migrare.**

---

## Probleme rămase din audit (NErezolvate încă)

- 🔵 Două sisteme de chat paralele (Node.js + Python SocketIO) — decizie de arhitectură.
- 🔵 60 imagini fără alt text — îmbunătățire de accesibilitate.
