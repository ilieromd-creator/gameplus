import os

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\tournaments\routes.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update create_game for map_pool list and perspective
if 'perspective = request.form.get' not in content:
    content = content.replace(
        "map_pool    = request.form.get('map_pool', '')",
        """map_list = request.form.getlist('map_pool')
        if map_list and len(map_list) > 0 and map_list[0] != '':
            map_pool = ', '.join(map_list)
        else:
            map_pool = request.form.get('map_pool', '')
        perspective = request.form.get('perspective', 'FPP')"""
    )

if 'perspective=perspective' not in content:
    content = content.replace(
        "map_pool=map_pool, badge_name=badge_name",
        "map_pool=map_pool, perspective=perspective, badge_name=badge_name"
    )

# 2. Update edit for map_pool and perspective
if 't.perspective = request.form.get' not in content:
    content = content.replace(
        "t.map_pool    = request.form.get('map_pool', '')",
        """map_list = request.form.getlist('map_pool')
        if map_list and len(map_list) > 0 and map_list[0] != '':
            t.map_pool = ', '.join(map_list)
        else:
            t.map_pool = request.form.get('map_pool', '')
        t.perspective = request.form.get('perspective', 'FPP')"""
    )


# 3. Update start_tournament
start_old = """    if t.generate_bracket():
        flash('Bracket generat! Turneul a început!', 'success')
    else:
        flash('Eroare la generarea bracket-ului.', 'danger')"""

start_new = """    if t.format == 'battle_royale':
        if t.generate_br_groups():
            flash('Faza grupelor Battle Royale a fost generată!', 'success')
        else:
            flash('Eroare la generarea meciurilor BR.', 'danger')
    else:
        if t.generate_bracket():
            flash('Bracket generat! Turneul a început!', 'success')
        else:
            flash('Eroare la generarea bracket-ului.', 'danger')"""

if "if t.format == 'battle_royale':" not in content:
    content = content.replace(start_old, start_new)


with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("routes.py patched!")
