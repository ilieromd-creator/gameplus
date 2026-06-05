import re

routes_path = 'app/tournaments/routes.py'
with open(routes_path, 'r', encoding='utf-8') as f:
    content = f.read()

if 'def generate_bracket(tid):' not in content:
    # We will inject the route right before @tournaments.route('/<int:tid>/matches') or somewhere safe
    # Let's just append it to the end of the file
    route_code = """

@tournaments.route('/<int:tid>/generate_bracket', methods=['POST'])
@login_required
def generate_bracket(tid):
    t = Tournament.query.get_or_404(tid)
    
    # Doar adminii, creatorul sau staff-ul pot genera
    is_allowed = False
    if current_user.is_admin or current_user.id == t.created_by:
        is_allowed = True
    else:
        from app.models import TournamentStaff
        if TournamentStaff.query.filter_by(tournament_id=tid, user_id=current_user.id).first():
            is_allowed = True
            
    if not is_allowed:
        flash('Nu ai permisiunea de a genera tabloul.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))

    if t.status != 'registration':
        flash('Turneul a început deja!', 'warning')
        return redirect(url_for('tournaments.detail', tid=tid))

    if t.format != 'single_elimination':
        flash('Acest buton este doar pentru turneele Single Elimination.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))

    if t.generate_bracket():
        flash('Tabloul eliminatoriu a fost generat cu succes!', 'success')
    else:
        flash('Nu sunt suficienți participanți pentru a genera tabloul.', 'danger')
        
    return redirect(url_for('tournaments.detail', tid=tid))
"""
    with open(routes_path, 'a', encoding='utf-8') as f:
        f.write(route_code)
    print("Route added successfully.")
else:
    print("Route already exists.")
