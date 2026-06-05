import sqlite3
c = sqlite3.connect('instance/gameplus.db')
columns = [row[1] for row in c.execute('PRAGMA table_info(tournaments)')]
print(columns)
if 'min_team_size' in columns:
    print('min_team_size exists')
else:
    print('min_team_size DOES NOT EXIST')
