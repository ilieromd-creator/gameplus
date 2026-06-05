import os

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\tournaments\routes.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

br_routes = """
@tournaments.route('/br_meci/<int:mid>')
def br_match_detail(mid):
    from app.models import BRMatch
    m = BRMatch.query.get_or_404(mid)
    # Sort scores by placement
    scores = m.scores.order_by(db.case(
        (BRMatchScore.placement == None, 1),
        else_=0
    ), BRMatchScore.placement.asc()).all()
    return render_template('tournaments/br_match_detail.html', match=m, scores=scores)

@tournaments.route('/br_meci/<int:mid>/scor', methods=['POST'])
@login_required
def br_update_score(mid):
    from app.models import BRMatch, BRMatchScore, TournamentStaff
    m = BRMatch.query.get_or_404(mid)
    
    is_allowed = False
    if current_user.is_admin or current_user.id == m.tournament.created_by:
        is_allowed = True
    elif TournamentStaff.query.filter_by(tournament_id=m.tournament_id, user_id=current_user.id).first():
        is_allowed = True
        
    if not is_allowed:
        abort(403)
        
    m.status = request.form.get('status', 'finished')
    m.map_name = request.form.get('map_name', 'Erangel')
    
    points_map = {1: 10, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2, 7: 1, 8: 1} # S.U.P.E.R. points
    
    for score in m.scores:
        placement_str = request.form.get(f'placement_{score.id}')
        kills_str = request.form.get(f'kills_{score.id}')
        
        if placement_str and placement_str.isdigit():
            score.placement = int(placement_str)
            score.placement_points = points_map.get(score.placement, 0)
        else:
            score.placement = None
            score.placement_points = 0
            
        if kills_str and kills_str.isdigit():
            score.kills = int(kills_str)
        else:
            score.kills = 0
            
        score.total_points = score.placement_points + score.kills
        
    db.session.commit()
    flash('Scorurile meciului Battle Royale au fost salvate!', 'success')
    return redirect(url_for('tournaments.br_match_detail', mid=mid))
"""

if '@tournaments.route(\'/br_meci/<int:mid>\')' not in content:
    content += "\n" + br_routes

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("br_routes patched!")
