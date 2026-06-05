"""
fix_group_name_bug.py
---------------------
Script standalone care rezolvă bug-ul:
  OperationalError: no such column: tournament_participants.group_name

Rulează DIN FOLDERUL RĂDĂCINĂ AL PROIECTULUI (unde se află run.py):
  python fix_group_name_bug.py

Ce face:
  1. Detectează automat DB-ul (gameplus.db sau app.db)
  2. Verifică dacă coloana group_name există deja
  3. Dacă NU există → o adaugă cu ALTER TABLE (safe, fără pierderi de date)
  4. Verifică și celelalte coloane lipsă din aceeași migrare
  5. Printează un raport clar cu ce s-a făcut
"""

import sqlite3
import os
import sys


def find_db():
    """Găsește fișierul .db al proiectului."""
    candidates = [
        os.path.join("instance", "gameplus.db"),
        os.path.join("instance", "app.db"),
        "gameplus.db",
        "app.db",
    ]
    for path in candidates:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path
    return None


def get_columns(cursor, table):
    """Returnează lista de coloane ale unui tabel."""
    cursor.execute(f"PRAGMA table_info({table})")
    return [row[1] for row in cursor.fetchall()]


def check_table_exists(cursor, table):
    """Verifică dacă un tabel există în DB."""
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
    )
    return cursor.fetchone() is not None


def main():
    print("=" * 60)
    print("  GamePlus — Fix bug group_name")
    print("=" * 60)

    db_path = find_db()
    if not db_path:
        print("\n❌ EROARE: Nu am găsit fișierul .db în folderul instance/")
        print("   Asigură-te că rulezi scriptul din rădăcina proiectului.")
        sys.exit(1)

    print(f"\n✅ DB găsit: {db_path}")
    print(f"   Dimensiune: {os.path.getsize(db_path) / 1024:.1f} KB\n")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # ── 1. Verificări preliminare ──────────────────────────────────
    tables_to_check = {
        "tournament_participants": [
            ("group_name", "TEXT"),
        ],
        "users": [
            ("last_seen", "DATETIME"),
            ("wins",   "INTEGER DEFAULT 0"),
            ("losses", "INTEGER DEFAULT 0"),
            ("trophies_count", "INTEGER DEFAULT 0"),
            ("elo_rating",         "INTEGER DEFAULT 1000"),
            ("current_win_streak", "INTEGER DEFAULT 0"),
            ("highest_win_streak", "INTEGER DEFAULT 0"),
            ("city", "TEXT DEFAULT ''"),
        ],
        "notifications": [
            ("action_url", "TEXT"),
        ],
        "tournaments": [
            ("sponsor1_link", "TEXT"),
            ("sponsor2_link", "TEXT"),
            ("header_sponsor1_file", "TEXT"),
            ("header_sponsor1_title", "TEXT"),
            ("header_sponsor1_link", "TEXT"),
            ("header_sponsor2_file", "TEXT"),
            ("header_sponsor2_title", "TEXT"),
            ("header_sponsor2_link", "TEXT"),
            ("region", "TEXT"),
            ("platform", "TEXT"),
            ("map_pool", "TEXT"),
            ("perspective", "TEXT"),
            ("badge_name", "TEXT"),
            ("min_team_size", "INTEGER DEFAULT 1"),
            ("max_team_size", "INTEGER DEFAULT 5"),
            ("registration_deadline_hours", "INTEGER DEFAULT 0"),
            ("pick_ban_format", "TEXT"),
            ("created_by", "INTEGER"),
            ("created_at", "DATETIME"),
            ("winner_user_id", "INTEGER"),
            ("winner_team_id", "INTEGER"),
        ],
        "teams": [
            ("wins",   "INTEGER DEFAULT 0"),
            ("losses", "INTEGER DEFAULT 0"),
            ("trophies_count", "INTEGER DEFAULT 0"),
            ("elo_rating",         "INTEGER DEFAULT 1000"),
            ("current_win_streak", "INTEGER DEFAULT 0"),
            ("highest_win_streak", "INTEGER DEFAULT 0"),
            ("city", "TEXT DEFAULT ''"),
        ],
    }

    added = []
    already_ok = []
    skipped_tables = []

    for table, columns in tables_to_check.items():
        if not check_table_exists(cursor, table):
            skipped_tables.append(table)
            print(f"  ⚠️  Tabelul '{table}' nu există (skip)")
            continue

        existing = get_columns(cursor, table)

        for col_name, col_type in columns:
            if col_name not in existing:
                try:
                    cursor.execute(
                        f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}"
                    )
                    added.append(f"{table}.{col_name}")
                    print(f"  ✅ ADĂUGAT: {table}.{col_name} ({col_type})")
                except sqlite3.OperationalError as e:
                    print(f"  ❌ EROARE la {table}.{col_name}: {e}")
            else:
                already_ok.append(f"{table}.{col_name}")

    conn.commit()

    # ── 2. Raport final ────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  RAPORT")
    print("=" * 60)

    if added:
        print(f"\n✅ Coloane adăugate ({len(added)}):")
        for col in added:
            print(f"   + {col}")
    else:
        print("\n✅ Nicio coloană nouă de adăugat.")

    if already_ok:
        print(f"\n✔  Coloane deja existente ({len(already_ok)}): {len(already_ok)} OK")

    print("\n🎯 FIX APLICAT. Acum repornește aplicația Flask.")
    print("   Pagina de profil nu mai trebuie să crape cu group_name.\n")

    conn.close()


if __name__ == "__main__":
    main()
