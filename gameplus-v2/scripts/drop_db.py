import os

db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'gameplus.db')

if os.path.exists(db_path):
    os.remove(db_path)
    print(f"Baza de date {db_path} a fost ștearsă cu succes!")
else:
    print(f"Baza de date nu exista la locația: {db_path}")
