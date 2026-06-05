with open('app/main/routes.py', 'r', encoding='utf-8') as f:
    content = f.read()

new_routes = """
@main.route('/api/friend_requests/pending')
@login_required
def get_pending_friend_requests():
    from app.models import Friendship
    requests = Friendship.query.filter_by(friend_id=current_user.id, status='pending').all()
    from flask import jsonify
    return jsonify([{
        'id': r.id,
        'sender': r.user.username,
        'created_at': r.created_at.strftime('%H:%M') if r.created_at else ''
    } for r in requests])

@main.route('/api/team_invites/pending')
@login_required
def get_pending_team_invites():
    from app.models import TeamInvite
    invites = TeamInvite.query.filter_by(user_id=current_user.id, status='pending', type='invite').all()
    from flask import jsonify
    return jsonify([{
        'id': i.id,
        'team_name': i.team.name,
        'created_at': i.created_at.strftime('%H:%M') if i.created_at else ''
    } for i in invites])
"""

if 'get_pending_friend_requests' not in content:
    content = content.replace("@main.route('/OneSignalSDKWorker.js')", new_routes + "\n@main.route('/OneSignalSDKWorker.js')")
    with open('app/main/routes.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Added friend and team pending APIs')
