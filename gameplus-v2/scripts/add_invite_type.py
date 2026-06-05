import sqlite3
import os

# Calea către baza de date
db_path = os.path.join(os.path.dirname(__file__), '..', 'instance', 'gameplus.db')

def add_column():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Adăugăm coloana 'type' cu valoarea implicită 'invite'
        cursor.execute("ALTER TABLE team_invites ADD COLUMN type VARCHAR(20) DEFAULT 'invite'")
        conn.commit()
        print("Coloana 'type' a fost adăugată cu succes în tabela 'team_invites'.")
    except sqlite3.OperationalError as e:
        print(f"Eroare (posibil coloana există deja): {e}")
        
    conn.close()

if __name__ == '__main__':
    add_column()
