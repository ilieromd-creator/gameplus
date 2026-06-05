import sys
import re

def patch():
    with open('app/tournaments/routes.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # We want to replace lines 391 to 409 in routes.py
    pattern = r"    score1    = int\(request\.form\.get\('score1', 0\)\)\n    score2    = int\(request\.form\.get\('score2', 0\)\)\n    winner_id = int\(request\.form\.get\('winner_id'\)\)\n    stream_url = request\.form\.get\('stream_url', ''\)\.strip\(\)\n    \n    m\.score1    = score1\n    m\.score2    = score2\n    m\.stream_url = stream_url if stream_url else None\n    if m\.tournament\.type == 'solo':\n        m\.winner_user_id = winner_id\n        win_id = winner_id\n    else:\n        m\.winner_id = winner_id\n        win_id = winner_id\n        \n    was_finished = m\.status == 'finished'\n\n    m\.status    = 'finished'\n    m\.played_at = datetime\.now\(timezone\.utc\)"

    replacement = """    import json
    best_of = m.tournament.best_of or 1
    stream_url = request.form.get('stream_url', '').strip()
    m.stream_url = stream_url if stream_url else None

    if best_of > 1:
        games_data = []
        t1_wins = 0
        t2_wins = 0
        for i in range(1, best_of + 1):
            s1 = request.form.get(f'game{i}_score1')
            s2 = request.form.get(f'game{i}_score2')
            if s1 and s2:
                s1 = int(s1)
                s2 = int(s2)
                gw = 1 if s1 > s2 else (2 if s2 > s1 else 0)
                if gw == 1: t1_wins += 1
                if gw == 2: t2_wins += 1
                games_data.append({'game': i, 'score1': s1, 'score2': s2, 'winner': gw})

        m.games_data = json.dumps(games_data)
        m.score1 = t1_wins
        m.score2 = t2_wins
        req_wins = (best_of // 2) + 1

        if t1_wins >= req_wins:
            winner_id = m.team1_id if m.tournament.type != 'solo' else m.user1_id
            is_match_over = True
        elif t2_wins >= req_wins:
            winner_id = m.team2_id if m.tournament.type != 'solo' else m.user2_id
            is_match_over = True
        else:
            is_match_over = False
            
        if not is_match_over:
            from app.extensions import db
            m.status = 'live'
            db.session.commit()
            flash('Scor joc salvat. Seria continuă.', 'info')
            return redirect(url_for('tournaments.detail', tid=m.tournament_id))
    else:
        m.score1 = int(request.form.get('score1', 0))
        m.score2 = int(request.form.get('score2', 0))
        winner_id = int(request.form.get('winner_id'))
        is_match_over = True

    if m.tournament.type == 'solo':
        m.winner_user_id = winner_id
        win_id = winner_id
    else:
        m.winner_id = winner_id
        win_id = winner_id
        
    was_finished = m.status == 'finished'

    m.status    = 'finished'
    m.played_at = datetime.now(timezone.utc)"""
    
    new_content = re.sub(pattern, replacement, content, count=1)
    if new_content == content:
        print("Failed to match pattern.")
    else:
        with open('app/tournaments/routes.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Successfully patched routes.py")

if __name__ == '__main__':
    patch()
