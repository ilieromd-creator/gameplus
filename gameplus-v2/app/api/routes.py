from flask import jsonify, request
from app.api import api
from app.models import Tournament, Match, Team, User
from app import db

@api.route('/tournaments')
def get_tournaments():
    ts = Tournament.query.order_by(Tournament.created_at.desc()).all()
    return jsonify([{
        'id': t.id, 'name': t.name, 'game': t.game,
        'status': t.status, 'max_teams': t.max_teams,
        'participants': t.participant_count(),
        'prize_pool': t.prize_pool,
    } for t in ts])

@api.route('/matches/live')
def get_live_matches():
    from flask_login import current_user
    from app.models import Prediction
    ms = Match.query.filter_by(status='live').all()
    data = []
    for m in ms:
        team1_name = m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE')
        team2_name = m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE')
        team1_logo = m.team1.logo_file if m.team1 else (m.user1.avatar_file if m.user1 else None)
        team2_logo = m.team2.logo_file if m.team2 else (m.user2.avatar_file if m.user2 else None)
        
        preds = Prediction.query.filter_by(match_id=m.id).all()
        total_preds = len(preds)
        p1 = len([p for p in preds if p.winner_id == m.team1_id and m.team1_id is not None])
        p2 = len([p for p in preds if p.winner_id == m.team2_id and m.team2_id is not None])
        pct1 = int((p1 / total_preds) * 100) if total_preds > 0 else 50
        pct2 = int((p2 / total_preds) * 100) if total_preds > 0 else 50
        
        user_pred = None
        if current_user.is_authenticated:
            up = Prediction.query.filter_by(match_id=m.id, user_id=current_user.id).first()
            if up:
                user_pred = up.winner_id
                
        data.append({
            'id': m.id,
            'tournament_id': m.tournament_id,
            'tournament_name': m.tournament.name,
            'tournament_bg_file': m.tournament.bg_file,
            'tournament_logo': m.tournament.logo_file,
            'tournament_type': m.tournament.type,
            'game': m.tournament.game,
            'round': m.round,
            'status': m.status,
            'team1': {'id': m.team1_id or m.user1_id, 'name': team1_name, 'logo': team1_logo, 'elo': m.team1.elo_rating if m.team1 else (m.user1.elo_rating if m.user1 else 1000)},
            'team2': {'id': m.team2_id or m.user2_id, 'name': team2_name, 'logo': team2_logo, 'elo': m.team2.elo_rating if m.team2 else (m.user2.elo_rating if m.user2 else 1000)},
            'score1': m.score1, 'score2': m.score2,
            'pct1': pct1,
            'pct2': pct2,
            'user_prediction': user_pred
        })
    return jsonify(data)

@api.route('/stats')
def get_stats():
    return jsonify({
        'users':       User.query.count(),
        'tournaments': Tournament.query.count(),
        'teams':       Team.query.count(),
        'matches':     Match.query.filter_by(status='finished').count(),
    })

@api.route('/turneu/<int:tid>/mesaje')
def get_chat_messages(tid):
    from app.models import TournamentChatMessage
    messages = TournamentChatMessage.query.filter_by(tournament_id=tid).order_by(TournamentChatMessage.created_at.asc()).all()
    return jsonify([{
        'username': m.user.username,
        'avatar': m.user.avatar_file,
        'message': m.message,
        'time': m.created_at.strftime('%H:%M')
    } for m in messages])

@api.route('/notificari')
def get_notifications():
    from flask_login import current_user
    if not current_user.is_authenticated:
        return jsonify({'total': 0})
        
    from app.models import Friendship, TeamInvite
    fr_requests = Friendship.query.filter_by(friend_id=current_user.id, status='pending').all()
    ti_invites = TeamInvite.query.filter_by(user_id=current_user.id, status='pending').all()
    
    return jsonify({
        'total': len(fr_requests) + len(ti_invites),
        'friend_requests': [{
            'id': r.id,
            'username': r.user.username,
            'avatar': r.user.avatar_file
        } for r in fr_requests],
        'team_invites': [{
            'id': i.id,
            'team_id': i.team_id,
            'team_name': i.team.name,
            'team_logo': i.team.logo_file
        } for i in ti_invites]
    })

@api.route('/check-username')
def check_username():
    username = request.args.get('username', '').strip()
    if not username:
        return jsonify({'available': False})
    user = User.query.filter_by(username=username).first()
    return jsonify({'available': user is None})

@api.route('/check-email')
def check_email():
    email = request.args.get('email', '').strip()
    if not email:
        return jsonify({'available': False})
    user = User.query.filter_by(email=email).first()
    return jsonify({'available': user is None})

@api.route('/bracket/swap', methods=['POST'])
def swap_matches():
    from flask_login import current_user
    if not current_user.is_authenticated or not current_user.is_admin:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 403
        
    data = request.get_json()
    if not data or 'match1' not in data or 'match2' not in data:
        return jsonify({'status': 'error', 'message': 'Invalid data'})
        
    m1 = Match.query.get(data['match1'])
    m2 = Match.query.get(data['match2'])
    
    if not m1 or not m2:
        return jsonify({'status': 'error', 'message': 'Match not found'})
        
    if m1.tournament_id != m2.tournament_id or m1.round != m2.round:
        return jsonify({'status': 'error', 'message': 'Puteți schimba doar meciuri din aceeași rundă a aceluiași turneu!'})
        
    # Swap teams/users
    m1.team1_id, m2.team1_id = m2.team1_id, m1.team1_id
    m1.team2_id, m2.team2_id = m2.team2_id, m1.team2_id
    m1.user1_id, m2.user1_id = m2.user1_id, m1.user1_id
    m1.user2_id, m2.user2_id = m2.user2_id, m1.user2_id
    
    # Also swap their status if one is BYE and the other is PENDING
    m1.status, m2.status = m2.status, m1.status
    
    db.session.commit()
    return jsonify({'status': 'success'})

@api.route('/messages/<int:friend_id>')
def get_direct_messages(friend_id):
    from flask_login import current_user
    if not current_user.is_authenticated:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
        
    from app.models import DirectMessage
    # Fetch messages between current_user and friend_id
    messages = DirectMessage.query.filter(
        ((DirectMessage.sender_id == current_user.id) & (DirectMessage.receiver_id == friend_id)) |
        ((DirectMessage.sender_id == friend_id) & (DirectMessage.receiver_id == current_user.id))
    ).order_by(DirectMessage.created_at.asc()).limit(50).all()
    
    # Mark as read
    unread = [m for m in messages if m.receiver_id == current_user.id and not m.is_read]
    for m in unread:
        m.is_read = True
    if unread:
        db.session.commit()
        
    return jsonify([{
        'id': m.id,
        'sender_id': m.sender_id,
        'sender_username': m.sender.username,
        'sender_avatar': m.sender.avatar_file,
        'message': m.message,
        'created_at': m.created_at.strftime('%H:%M'),
        'is_read': m.is_read
    } for m in messages])

@api.route('/friends')
def get_friends():
    from flask_login import current_user
    if not current_user.is_authenticated:
        return jsonify([])
        
    from app.models import Friendship
    import datetime
    
    # accepted friends
    friendships = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) | (Friendship.friend_id == current_user.id)) &
        (Friendship.status == 'accepted')
    ).all()
    
    friends = []
    now = datetime.datetime.now(datetime.timezone.utc)
    for f in friendships:
        friend = f.friend if f.user_id == current_user.id else f.user
        
        # Consider online if last_seen is within the last 5 minutes
        is_online = False
        if friend.last_seen:
            # Ensuring friend.last_seen is timezone-aware
            last_seen_aware = friend.last_seen
            if last_seen_aware.tzinfo is None:
                last_seen_aware = last_seen_aware.replace(tzinfo=datetime.timezone.utc)
            delta = now - last_seen_aware
            if delta.total_seconds() < 300: # 5 mins
                is_online = True
                
        friends.append({
            'id': friend.id,
            'username': friend.username,
            'avatar': friend.avatar_file,
            'is_online': is_online
        })
        
    # Sort online first
    friends.sort(key=lambda x: x['is_online'], reverse=True)
    return jsonify(friends)



# --- MOBILE APP API (V1) ---

from app import csrf
from app import limiter

# Validare comună pentru auth mobil
import re as _re
_EMAIL_RE = _re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
MIN_PASSWORD_LEN = 6
MIN_USERNAME_LEN = 3

@api.route('/v1/login', methods=['POST'])
@csrf.exempt
@limiter.limit('10 per minute', methods=['POST'])
@limiter.limit('30 per hour', methods=['POST'])
def mobile_login():
    data = request.get_json()
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({'status': 'error', 'message': 'Missing email or password'}), 400

    from app.models import User
    from flask_login import login_user

    # Login după email sau username (email case-insensitive, fără spații)
    login_id = (data['email'] or '').strip()
    password = data['password'] or ''
    if not login_id or not password:
        return jsonify({'status': 'error', 'message': 'Completează email-ul și parola.'}), 400

    user = User.query.filter(db.func.lower(User.email) == login_id.lower()).first()
    if not user:
        user = User.query.filter_by(username=login_id).first()

    if user and user.check_password(password):
        login_user(user, remember=True)
        return jsonify({
            'status': 'success',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'avatar': user.avatar_file,
                'level': user.level,
                'coins': user.coins
            }
        })
    return jsonify({'status': 'error', 'message': 'Date de conectare incorecte'}), 401

@api.route('/v1/tournaments', methods=['GET'])
def mobile_tournaments():
    ts = Tournament.query.order_by(Tournament.created_at.desc()).all()
    return jsonify({
        'status': 'success',
        'data': [{
            'id': t.id, 
            'name': t.name, 
            'game': t.game,
            'status': t.status, 
            'max_teams': t.max_teams,
            'participants': t.participant_count(),
            'prize_pool': t.prize_pool,
            'date': t.start_date.strftime('%Y-%m-%d %H:%M') if t.start_date else None,
            'logo': t.logo_file
        } for t in ts]
    })
@api.route('/v1/matches', methods=['GET'])
def mobile_matches():
    ms = Match.query.order_by(Match.created_at.desc()).limit(20).all()
    return jsonify({
        'status': 'success',
        'data': [{
            'id': m.id,
            'team1': m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE'),
            'team2': m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE'),
            'score1': m.score1,
            'score2': m.score2,
            'status': m.status,
            'tournament': m.tournament.name,
            'game': m.tournament.game,
            'round': m.round,
        } for m in ms]
    })

@api.route('/v1/register', methods=['POST'])
@csrf.exempt
@limiter.limit('5 per minute', methods=['POST'])
@limiter.limit('20 per hour', methods=['POST'])
def mobile_register():
    data = request.get_json()
    if not data or 'username' not in data or 'email' not in data or 'password' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import User

    username = (data['username'] or '').strip()
    email = (data['email'] or '').strip().lower()
    password = data['password'] or ''

    # Validare server-side (nu te baza doar pe client)
    if len(username) < MIN_USERNAME_LEN:
        return jsonify({'status': 'error', 'message': f'Username-ul trebuie să aibă minim {MIN_USERNAME_LEN} caractere.'}), 400
    if not _EMAIL_RE.match(email):
        return jsonify({'status': 'error', 'message': 'Adresa de email nu este validă.'}), 400
    if len(password) < MIN_PASSWORD_LEN:
        return jsonify({'status': 'error', 'message': f'Parola trebuie să aibă minim {MIN_PASSWORD_LEN} caractere.'}), 400

    # Verificări de unicitate, case-insensitive
    if User.query.filter(db.func.lower(User.username) == username.lower()).first():
        return jsonify({'status': 'error', 'message': 'Numele de utilizator este deja folosit'}), 400

    if User.query.filter(db.func.lower(User.email) == email).first():
        return jsonify({'status': 'error', 'message': 'Email-ul este deja folosit'}), 400

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    from flask_login import login_user
    login_user(user, remember=True)

    return jsonify({
        'status': 'success',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'avatar': user.avatar_file,
            'level': user.level,
            'coins': user.coins
        }
    })

@api.route('/v1/user/<int:uid>', methods=['GET'])
def mobile_user_info(uid):
    from app.models import User
    user = User.query.get_or_404(uid)
    
    # Calculate win rate, wins, losses, streaks dynamically
    teams = [m.team for m in user.memberships.all()]
    user_team_ids = [t.id for t in teams if t]
    
    finished_matches_query = Match.query.filter(
        (Match.user1_id == uid) | (Match.user2_id == uid) |
        (Match.team1_id.in_(user_team_ids)) |
        (Match.team2_id.in_(user_team_ids))
    ).filter_by(status='finished')
    
    matches_played = finished_matches_query.count()
    
    all_finished = finished_matches_query.all()
    wins = 0
    for m in all_finished:
        if m.winner_user_id == uid:
            wins += 1
        elif m.tournament.type != 'solo' and m.winner_id in user_team_ids:
            wins += 1
            
    losses = matches_played - wins
    win_rate = int((wins / matches_played * 100)) if matches_played > 0 else 0
    
    # Win/Loss streak (last 10 finished matches)
    sorted_finished = sorted(all_finished, key=lambda x: x.id, reverse=True)
    match_results = []
    for m in sorted_finished[:10]:
        if m.winner_user_id == uid:
            match_results.append('W')
        elif m.tournament.type != 'solo' and m.winner_id in user_team_ids:
            match_results.append('W')
        else:
            match_results.append('L')
            
    current_streak = 0
    streak_type = 'W'
    for r in match_results:
        if current_streak == 0:
            streak_type = r
            current_streak = 1
        elif r == streak_type:
            current_streak += 1
        else:
            break
            
    # Calculate trophies
    won_tournaments = []
    for t in user.tournaments_won:
        won_tournaments.append(t)
    for team in teams:
        for t in team.tournaments_won:
            if t not in won_tournaments:
                won_tournaments.append(t)
    trophies = len(won_tournaments)
    
    # Player Rating (FIFA style, cap 99)
    rating = min(99, int((win_rate * 0.4) + (trophies * 10) + (user.level * 3) + (matches_played * 0.5)))
    rating = max(rating, 40)

    # 1. Rival Competitiv (head-to-head stats)
    opponent_count = {}
    for m in all_finished:
        if m.tournament.type == 'solo':
            opp_id = m.user2_id if m.user1_id == uid else m.user1_id
            if opp_id:
                if opp_id not in opponent_count:
                    opponent_count[opp_id] = {'wins': 0, 'losses': 0}
                is_win = m.winner_user_id == uid
                if is_win:
                    opponent_count[opp_id]['wins'] += 1
                else:
                    opponent_count[opp_id]['losses'] += 1
    
    rival_data = None
    if opponent_count:
        rival_id = max(opponent_count, key=lambda k: opponent_count[k]['wins'] + opponent_count[k]['losses'])
        from app.models import User as DBUser
        rival_user = DBUser.query.get(rival_id)
        if rival_user:
            rival_data = {
                'id': rival_user.id,
                'username': rival_user.username,
                'avatar': rival_user.avatar_file,
                'wins': opponent_count[rival_id]['wins'],
                'losses': opponent_count[rival_id]['losses']
            }

    # 2. Activity Heatmap (last 18 weeks)
    import datetime as dt_mod
    from app.models import Activity
    today = dt_mod.date.today()
    current_week_sunday = today - dt_mod.timedelta(days=(today.weekday() + 1) % 7)
    start_date = current_week_sunday - dt_mod.timedelta(weeks=17)  # 18 weeks total
    start_datetime = dt_mod.datetime.combine(start_date, dt_mod.time.min)

    activity_by_day = {}
    db_activities = user.activities.filter(Activity.created_at >= start_datetime).all()
    for act in db_activities:
        if act.created_at:
            d = act.created_at.date()
            activity_by_day[d] = activity_by_day.get(d, 0) + 1
            
    recent_matches_db = finished_matches_query.filter(Match.played_at >= start_datetime).all()
    for m in recent_matches_db:
        if m.played_at:
            d = m.played_at.date()
            activity_by_day[d] = activity_by_day.get(d, 0) + 1
            
    heatmap_days = []
    current_date = start_date
    while current_date <= today:
        count = activity_by_day.get(current_date, 0)
        if count == 0: level = 0
        elif count <= 2: level = 1
        elif count <= 4: level = 2
        elif count <= 8: level = 3
        else: level = 4
        
        heatmap_days.append({
            'date_str': current_date.strftime('%Y-%m-%d'),
            'count': count,
            'level': level
        })
        current_date += dt_mod.timedelta(days=1)

    # 3. Achievements (locked/unlocked)
    from app.models import Achievement, UserAchievement
    user_ach_ids = [ua.achievement_id for ua in UserAchievement.query.filter_by(user_id=uid).all()]
    all_achievements = Achievement.query.all()
    
    achievements_data = [{
        'id': ach.id,
        'name': ach.name,
        'description': ach.description,
        'icon': ach.icon,
        'unlocked': ach.id in user_ach_ids
    } for ach in all_achievements]

    # 3.5. Inventory (Shop Items)
    from app.shop.routes import SHOP_ITEMS
    import json
    try:
        user_item_ids = json.loads(user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        user_item_ids = []
        
    inventory_data = []
    for item_id in user_item_ids:
        # Find item in SHOP_ITEMS
        for item in SHOP_ITEMS:
            if item['id'] == item_id:
                inventory_data.append(item)
                break

    # 4. Won Tournaments
    won_tournaments_data = [{
        'id': t.id,
        'name': t.name,
        'game': t.game
    } for t in won_tournaments]

    # 5. Participated Tournaments
    participated_tournaments_data = [{
        'id': p.tournament.id,
        'name': p.tournament.name,
        'game': p.tournament.game,
        'status': p.tournament.status,
        'participants': p.tournament.participant_count(),
        'max_teams': p.tournament.max_teams
    } for p in user.tournaments_participated if p.tournament]

    # 6. Recent Matches
    user_matches_data = [{
        'id': m.id,
        'tournament_name': m.tournament.name,
        'game': m.tournament.game,
        'round': m.round,
        'team1': m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE'),
        'team2': m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE'),
        'score1': m.score1,
        'score2': m.score2,
        'winner_name': (m.team1.name if m.winner_id == m.team1_id else m.team2.name) if m.tournament.type != 'solo' else ((m.user1.username if m.winner_user_id == m.user1_id else m.user2.username) if m.winner_user_id else None),
        'user_won': (m.winner_user_id == uid) or (m.tournament.type != 'solo' and m.winner_id in user_team_ids),
        'played_at': m.played_at.strftime('%Y-%m-%d %H:%M') if m.played_at else None
    } for m in sorted_finished[:15]]
    
    return jsonify({
        'status': 'success',
        'data': {
            'id': user.id,
            'username': user.username,
            'avatar': user.avatar_file,
            'banner': user.banner_file,
            'level': user.level,
            'coins': user.coins,
            'matches_played': matches_played,
            'win_rate': win_rate,
            'wins': wins,
            'losses': losses,
            'bio': user.bio or '',
            'favorite_game': user.favorite_game or '',
            'console': user.console or '',
            'discord_id': user.discord_id or '',
            'city': user.city or '',
            'first_name': user.first_name or '',
            'last_name': user.last_name or '',
            'country': user.country or 'MD',
            'social_telegram': user.social_telegram or '',
            'social_whatsapp': user.social_whatsapp or '',
            'social_youtube': user.social_youtube or '',
            'social_tiktok': user.social_tiktok or '',
            'social_instagram': user.social_instagram or '',
            'social_facebook': user.social_facebook or '',
            'social_discord': user.social_discord or '',
            'social_steam': user.social_steam or '',
            'card_stats': user.card_stats,
            'elo_rating': user.elo_rating or 1000,
            'current_win_streak': current_streak,
            'streak_type': streak_type if current_streak > 0 else 'W',
            'highest_win_streak': user.highest_win_streak or 0,
            'badges': user.badges or '',
            'match_results': match_results,
            'trophies': trophies,
            'rating': rating,
            'xp': user.xp or 0,
            'xp_for_next': user.level * 500,
            
            # Custom Shop Items
            'profile_color': user.profile_color or '',
            'profile_frame': user.profile_frame or '',
            'profile_animation': user.profile_animation or '',
            'profile_banner_style': user.profile_banner_style or '',
            'banner_frame': user.banner_frame or '',
            'message_theme': user.message_theme or '',
            
            # Expanded fields
            'rival': rival_data,
            'heatmap_days': heatmap_days,
            'achievements': achievements_data,
            'inventory': inventory_data,
            'won_tournaments': won_tournaments_data,
            'participated_tournaments': participated_tournaments_data,
            'recent_matches': user_matches_data
        }
    })

@api.route('/v1/leaderboard', methods=['GET'])
def mobile_leaderboard():
    from app.models import User
    users = User.query.order_by(User.coins.desc()).limit(50).all()
    
    return jsonify({
        'status': 'success',
        'data': [{
            'id': u.id,
            'username': u.username,
            'avatar': u.avatar_file,
            'coins': u.coins,
            'level': u.level
        } for u in users]
    })

@api.route('/v1/tournament/<int:tid>', methods=['GET'])
def mobile_tournament_details(tid):
    t = Tournament.query.get_or_404(tid)
    participants = []
    if t.type != 'solo':
        from app.models import TournamentParticipant
        for p in t.participants:
            participants.append({'id': p.team_id, 'name': p.team.name, 'logo': p.team.logo_file})
    else:
        for p in t.participants:
            participants.append({'id': p.user_id, 'name': p.user.username, 'logo': p.user.avatar_file})
            
    sponsors = []
    if t.sponsor1_file: sponsors.append({'file': t.sponsor1_file, 'title': t.sponsor1_title, 'link': t.sponsor1_link})
    if t.sponsor2_file: sponsors.append({'file': t.sponsor2_file, 'title': t.sponsor2_title, 'link': t.sponsor2_link})
    
    matches = []
    if t.format != 'battle_royale':
        from app.models import Match
        all_matches = t.matches.order_by(Match.round.asc(), Match.match_number.asc()).all()
        for m in all_matches:
            team1_name = m.team1.name if m.team1 else (m.user1.username if m.user1 else 'TBD')
            team2_name = m.team2.name if m.team2 else (m.user2.username if m.user2 else 'TBD')
            team1_logo = m.team1.logo_file if m.team1 else (m.user1.avatar_file if m.user1 else None)
            team2_logo = m.team2.logo_file if m.team2 else (m.user2.avatar_file if m.user2 else None)
            matches.append({
                'id': m.id,
                'round': m.round,
                'status': m.status,
                'score1': m.score1,
                'score2': m.score2,
                'team1': {'id': m.team1_id or m.user1_id, 'name': team1_name, 'logo': team1_logo},
                'team2': {'id': m.team2_id or m.user2_id, 'name': team2_name, 'logo': team2_logo}
            })
            
    return jsonify({
        'status': 'success',
        'data': {
            'id': t.id,
            'name': t.name,
            'game': t.game,
            'status': t.status,
            'prize_pool': t.prize_pool,
            'max_teams': t.max_teams,
            'start_date': t.start_date.strftime('%Y-%m-%d %H:%M') if t.start_date else None,
            'logo': t.logo_file,
            'bg_file': t.bg_file,
            'type': t.type,
            'format': t.format,
            'best_of': t.best_of,
            'currency': t.currency,
            'region': t.region,
            'platform': t.platform,
            'perspective': t.perspective,
            'badge_name': t.badge_name,
            'map_pool': [m.strip() for m in (t.map_pool or '').split(',') if m.strip()],
            'location_type': t.location_type,
            'rules': t.rules,
            'participants_count': t.participant_count(),
            'participants': participants,
            'description': t.description,
            'sponsors': sponsors,
            'header_sponsor1_file': t.header_sponsor1_file,
            'header_sponsor1_title': t.header_sponsor1_title,
            'header_sponsor1_link': t.header_sponsor1_link,
            'header_sponsor2_file': t.header_sponsor2_file,
            'header_sponsor2_title': t.header_sponsor2_title,
            'header_sponsor2_link': t.header_sponsor2_link,
            'matches': matches
        }
    })

@api.route('/v1/match/<int:mid>', methods=['GET'])
def mobile_match_details(mid):
    m = Match.query.get_or_404(mid)
    
    team1_name = m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE')
    team2_name = m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE')
    team1_logo = m.team1.logo_file if m.team1 else (m.user1.avatar_file if m.user1 else None)
    team2_logo = m.team2.logo_file if m.team2 else (m.user2.avatar_file if m.user2 else None)
    
    return jsonify({
        'status': 'success',
        'data': {
            'id': m.id,
            'tournament_id': m.tournament_id,
            'tournament_name': m.tournament.name,
            'tournament_bg_file': m.tournament.bg_file,
            'tournament_logo': m.tournament.logo_file,
            'tournament_type': m.tournament.type,
            'game': m.tournament.game,
            'round': m.round,
            'status': m.status,
            'is_team_match': bool(m.team1_id and m.team2_id),
            'has_map_pool': bool(m.veto_map_pool()),
            'team1': {'id': m.team1_id or m.user1_id, 'name': team1_name, 'logo': team1_logo},
            'team2': {'id': m.team2_id or m.user2_id, 'name': team2_name, 'logo': team2_logo},
            'score1': m.score1,
            'score2': m.score2,
            'played_at': m.played_at.strftime('%Y-%m-%d %H:%M') if m.played_at else None
        }
    })

@api.route('/v1/shop/<int:uid>', methods=['GET'])
def mobile_shop(uid):
    from app.shop.routes import SHOP_ITEMS
    from app.models import User
    import json
    
    user = User.query.get_or_404(uid)
    try:
        purchased = json.loads(user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased = []
        
    return jsonify({
        'status': 'success',
        'data': {
            'items': SHOP_ITEMS,
            'purchased': purchased,
            'user_coins': user.coins
        }
    })

@api.route('/v1/shop/buy', methods=['POST'])
@csrf.exempt
def mobile_shop_buy():
    data = request.get_json()
    if not data or 'uid' not in data or 'item_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.shop.routes import SHOP_ITEMS
    from app.models import User
    import json
    
    uid = data['uid']
    item_id = data['item_id']
    
    user = User.query.get(uid)
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizator invalid'}), 404
        
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        return jsonify({'status': 'error', 'message': 'Obiectul nu a fost găsit'}), 404
        
    try:
        purchased = json.loads(user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased = []
        
    if item_id in purchased:
        return jsonify({'status': 'error', 'message': 'Deții deja acest obiect!'}), 400
        
    if (user.coins or 0) < item['price']:
        return jsonify({'status': 'error', 'message': 'Nu ai suficiente monede GP!'}), 400
        
    # Procesare tranzacție
    user.coins = (user.coins or 0) - item['price']
    purchased.append(item_id)
    user.purchased_items = json.dumps(purchased)
    
    # Aplicare efect
    if item['type'] == 'badge':
        badges = user.badges.split(',') if user.badges else []
        badge_name = item.get('value', 'VIP')
        if badge_name not in badges:
            badges.append(badge_name)
            user.badges = ','.join(badges)
    elif item['type'] == 'profile_color':
        user.profile_color = item['value']
        
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': f'Ai cumpărat cu succes: {item["name"]}',
        'new_coins': user.coins
    })

@api.route('/v1/shop/equip', methods=['POST'])
@csrf.exempt
def mobile_shop_equip():
    data = request.get_json()
    if not data or 'uid' not in data or 'item_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.shop.routes import SHOP_ITEMS
    from app.models import User
    import json
    
    uid = data['uid']
    item_id = data['item_id']
    
    user = User.query.get(uid)
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizator invalid'}), 404
        
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        return jsonify({'status': 'error', 'message': 'Obiectul nu a fost găsit'}), 404
        
    try:
        purchased = json.loads(user.purchased_items or '[]')
    except:
        purchased = []
        
    if item_id not in purchased:
        return jsonify({'status': 'error', 'message': 'Nu deții acest obiect!'}), 403
        
    if item['type'] == 'profile_color':
        user.profile_color = item['value']
    elif item['type'] == 'profile_font':
        user.profile_font = item['value']
    elif item['type'] == 'site_font':
        user.site_font = item['value']
    elif item['type'] == 'profile_animation':
        user.profile_animation = item['value']
    elif item['type'] == 'profile_frame':
        user.profile_frame = item['value']
    elif item['type'] == 'profile_banner_style':
        user.profile_banner_style = item['value']
    elif item['type'] == 'banner_frame':
        user.banner_frame = item['value']
    elif item['type'] == 'message_theme':
        user.message_theme = item['value']
        
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': f'Ai echipat: {item["name"]}'
    })

@api.route('/v1/shop/unequip', methods=['POST'])
@csrf.exempt
def mobile_shop_unequip():
    data = request.get_json()
    if not data or 'uid' not in data or 'item_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.shop.routes import SHOP_ITEMS
    from app.models import User
    
    uid = data['uid']
    item_id = data['item_id']
    
    user = User.query.get(uid)
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizator invalid'}), 404
        
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        return jsonify({'status': 'error', 'message': 'Obiectul nu a fost găsit'}), 404
        
    if item['type'] == 'profile_color':
        user.profile_color = None
    elif item['type'] == 'profile_font':
        user.profile_font = None
    elif item['type'] == 'site_font':
        user.site_font = None
    elif item['type'] == 'profile_animation':
        user.profile_animation = None
    elif item['type'] == 'profile_frame':
        user.profile_frame = None
    elif item['type'] == 'profile_banner_style':
        user.profile_banner_style = None
    elif item['type'] == 'banner_frame':
        user.banner_frame = None
    elif item['type'] == 'message_theme':
        user.message_theme = None
        
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': f'Ai dezactivat: {item["name"]}'
    })

@api.route('/v1/friends/<int:uid>', methods=['GET'])
def mobile_friends(uid):
    from app.models import Friendship, User
    import datetime
    
    user = User.query.get_or_404(uid)
    
    friendships = Friendship.query.filter(
        ((Friendship.user_id == uid) | (Friendship.friend_id == uid)) &
        (Friendship.status == 'accepted')
    ).all()
    
    friends = []
    now = datetime.datetime.now(datetime.timezone.utc)
    for f in friendships:
        friend = f.friend if f.user_id == uid else f.user
        
        is_online = False
        if friend.last_seen:
            last_seen_aware = friend.last_seen
            if last_seen_aware.tzinfo is None:
                last_seen_aware = last_seen_aware.replace(tzinfo=datetime.timezone.utc)
            delta = now - last_seen_aware
            if delta.total_seconds() < 300:
                is_online = True
                
        friends.append({
            'id': friend.id,
            'username': friend.username,
            'avatar': friend.avatar_file,
            'level': friend.level,
            'is_online': is_online
        })
        
    friends.sort(key=lambda x: x['is_online'], reverse=True)
    return jsonify({'status': 'success', 'data': friends})

@api.route('/v1/messages/<int:uid>/<int:friend_id>', methods=['GET'])
def mobile_messages(uid, friend_id):
    from app.models import DirectMessage, User
    
    user = User.query.get_or_404(uid)
    friend = User.query.get_or_404(friend_id)
    
    messages = DirectMessage.query.filter(
        ((DirectMessage.sender_id == uid) & (DirectMessage.receiver_id == friend_id)) |
        ((DirectMessage.sender_id == friend_id) & (DirectMessage.receiver_id == uid))
    ).order_by(DirectMessage.created_at.asc()).limit(100).all()
    
    unread = [m for m in messages if m.receiver_id == uid and not m.is_read]
    for m in unread:
        m.is_read = True
    if unread:
        db.session.commit()
        
    return jsonify({
        'status': 'success',
        'friend': {'id': friend.id, 'username': friend.username},
        'data': [{
            'id': m.id,
            'sender_id': m.sender_id,
            'message': m.message,
            'created_at': m.created_at.strftime('%H:%M')
        } for m in messages]
    })

@api.route('/v1/messages/send', methods=['POST'])
@csrf.exempt
def mobile_send_message():
    data = request.get_json()
    if not data or 'sender_id' not in data or 'receiver_id' not in data or 'message' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import DirectMessage, User
    
    sender = User.query.get(data['sender_id'])
    receiver = User.query.get(data['receiver_id'])
    
    if not sender or not receiver:
        return jsonify({'status': 'error', 'message': 'Utilizator invalid'}), 404
        
    msg = data['message'].strip()
    if not msg:
        return jsonify({'status': 'error', 'message': 'Mesajul nu poate fi gol'}), 400
        
    new_msg = DirectMessage(sender_id=sender.id, receiver_id=receiver.id, message=msg)
    db.session.add(new_msg)
    db.session.commit()

    payload = {
        'id': new_msg.id,
        'sender_id': new_msg.sender_id,
        'sender_username': sender.username,
        'sender_avatar': sender.avatar_file,
        'receiver_id': new_msg.receiver_id,
        'message': new_msg.message,
        'created_at': new_msg.created_at.strftime('%H:%M')
    }

    # Emite live către ambii participanți (cei conectați prin socket cu joinUser)
    try:
        from app import socketio
        socketio.emit('new_dm', payload, to=f'user_{receiver.id}')
        socketio.emit('new_dm', payload, to=f'user_{sender.id}')
    except Exception:
        pass

    return jsonify({'status': 'success', 'data': payload})

@api.route('/v1/challenges/<int:uid>', methods=['GET'])
def mobile_challenges(uid):
    from app.models import Challenge, User
    
    # Doar cele pending
    challenges = Challenge.query.filter_by(receiver_id=uid, status='pending').order_by(Challenge.created_at.desc()).all()
    
    data = []
    for c in challenges:
        sender = User.query.get(c.sender_id)
        data.append({
            'id': c.id,
            'sender': {'id': sender.id, 'username': sender.username, 'avatar': sender.avatar_file},
            'game': c.game,
            'message': c.message,
            'created_at': c.created_at.strftime('%Y-%m-%d %H:%M')
        })
        
    return jsonify({'status': 'success', 'data': data})

@api.route('/v1/challenges/send', methods=['POST'])
@csrf.exempt
def mobile_send_challenge():
    data = request.get_json()
    if not data or 'sender_id' not in data or 'receiver_id' not in data or 'game' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import Challenge, User, Notification
    
    sender = User.query.get(data['sender_id'])
    receiver = User.query.get(data['receiver_id'])
    
    if not sender or not receiver:
        return jsonify({'status': 'error', 'message': 'Utilizator invalid'}), 404
        
    # Verificăm dacă există deja una pending
    existing = Challenge.query.filter_by(sender_id=sender.id, receiver_id=receiver.id, game=data['game'], status='pending').first()
    if existing:
        return jsonify({'status': 'error', 'message': 'Ai trimis deja o provocare în așteptare acestui jucător.'}), 400
        
    c = Challenge(
        sender_id=sender.id,
        receiver_id=receiver.id,
        game=data['game'],
        message=f"{sender.username} te-a provocat la un meci de {data['game']}!"
    )
    db.session.add(c)
    
    # Trimitem și o notificare standard
    n = Notification(
        user_id=receiver.id,
        title='Provocare Nouă!',
        message=f"{sender.username} te-a provocat la {data['game']}!",
        type='warning'
    )
    db.session.add(n)
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'Provocarea a fost trimisă cu succes!'})

@api.route('/v1/challenges/respond', methods=['POST'])
@csrf.exempt
def mobile_respond_challenge():
    data = request.get_json()
    if not data or 'challenge_id' not in data or 'action' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import Challenge, Notification
    
    c = Challenge.query.get_or_404(data['challenge_id'])
    
    if data['action'] == 'accept':
        c.status = 'accepted'
        msg = f"Provocarea ta la {c.game} a fost ACCEPTATĂ de jucător!"
    elif data['action'] == 'reject':
        c.status = 'rejected'
        msg = f"Provocarea ta la {c.game} a fost RESPINSĂ."
    else:
        return jsonify({'status': 'error', 'message': 'Acțiune invalidă'}), 400
        
    # Trimitem înapoi notificare sender-ului
    n = Notification(
        user_id=c.sender_id,
        title='Răspuns Provocare',
        message=msg,
        type='info'
    )
    db.session.add(n)
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': f'Provocare {c.status}!'})

@api.route('/v1/user/edit', methods=['POST'])
@csrf.exempt
def mobile_edit_profile():
    data = request.get_json()
    if not data or 'uid' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import User
    user = User.query.get(data['uid'])
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu există'}), 404
        
    # Update fields if provided
    if 'bio' in data:
        user.bio = data['bio'].strip()
    if 'favorite_game' in data:
        user.favorite_game = data['favorite_game'].strip()
    if 'console' in data:
        user.console = data['console'].strip()
    if 'discord_id' in data:
        user.discord_id = data['discord_id'].strip()
    if 'city' in data:
        user.city = data['city'].strip()
    if 'first_name' in data:
        user.first_name = data['first_name'].strip()
    if 'last_name' in data:
        user.last_name = data['last_name'].strip()
    if 'country' in data:
        user.country = data['country'].strip()
    if 'social_telegram' in data:
        user.social_telegram = data['social_telegram'].strip()
    if 'social_whatsapp' in data:
        user.social_whatsapp = data['social_whatsapp'].strip()
    if 'social_youtube' in data:
        user.social_youtube = data['social_youtube'].strip()
    if 'social_tiktok' in data:
        user.social_tiktok = data['social_tiktok'].strip()
    if 'social_instagram' in data:
        user.social_instagram = data['social_instagram'].strip()
    if 'social_facebook' in data:
        user.social_facebook = data['social_facebook'].strip()
    if 'social_discord' in data:
        user.social_discord = data['social_discord'].strip()
    if 'social_steam' in data:
        user.social_steam = data['social_steam'].strip()
        
    db.session.commit()
    
    return jsonify({
        'status': 'success', 
        'message': 'Profilul a fost actualizat!',
        'user': {
            'id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'bio': user.bio,
            'favorite_game': user.favorite_game,
            'console': user.console,
            'country': user.country,
            'social_telegram': user.social_telegram,
            'social_whatsapp': user.social_whatsapp,
            'social_youtube': user.social_youtube,
            'social_tiktok': user.social_tiktok,
            'social_instagram': user.social_instagram,
            'social_facebook': user.social_facebook,
            'social_discord': user.social_discord,
            'social_steam': user.social_steam,
            'discord_id': user.discord_id,
            'city': user.city
        }
    })


# --- TEAMS MOBILE API ---

@api.route('/v1/teams', methods=['GET'])
def mobile_get_teams():
    from app.models import Team
    teams = Team.query.order_by(Team.elo_rating.desc()).all()
    return jsonify({
        'status': 'success',
        'data': [{
            'id': t.id,
            'name': t.name,
            'tag': t.tag,
            'game': t.game,
            'description': t.description or '',
            'owner_id': t.owner_id,
            'logo_file': t.logo_file,
            'country': t.country or 'MD',
            'platforms': t.platforms or '',
            'wins': t.wins or 0,
            'losses': t.losses or 0,
            'elo_rating': t.elo_rating or 1000,
            'member_count': t.members.count()
        } for t in teams]
    })

@api.route('/v1/team/<int:tid>', methods=['GET'])
def mobile_get_team_detail(tid):
    from app.models import Team, TeamMember
    t = Team.query.get_or_404(tid)
    members = [{
        'id': m.user.id,
        'username': m.user.username,
        'avatar': m.user.avatar_file,
        'role': m.role
    } for m in t.members.all() if m.user]
    
    return jsonify({
        'status': 'success',
        'data': {
            'id': t.id,
            'name': t.name,
            'tag': t.tag,
            'game': t.game,
            'description': t.description or '',
            'owner_id': t.owner_id,
            'logo_file': t.logo_file,
            'social_discord': t.social_discord or '',
            'social_twitter': t.social_twitter or '',
            'social_instagram': t.social_instagram or '',
            'country': t.country or 'MD',
            'platforms': t.platforms or '',
            'wins': t.wins or 0,
            'losses': t.losses or 0,
            'elo_rating': t.elo_rating or 1000,
            'sponsor1_file': t.sponsor1_file,
            'sponsor2_file': t.sponsor2_file,
            'members': members
        }
    })

@api.route('/v1/team/create', methods=['POST'])
@csrf.exempt
def mobile_create_team():
    data = request.get_json()
    if not data or 'owner_id' not in data or 'name' not in data or 'tag' not in data or 'game' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import Team, TeamMember, User
    owner_id = int(data['owner_id'])
    name = data['name'].strip()
    tag = data['tag'].strip()
    game = data['game'].strip()
    description = data.get('description', '').strip()
    
    user = User.query.get(owner_id)
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu există'}), 404
        
    if Team.query.filter_by(name=name).first():
        return jsonify({'status': 'error', 'message': 'Există deja o echipă cu acest nume!'}), 400
        
    t = Team(name=name, tag=tag, game=game, description=description, owner_id=owner_id)
    db.session.add(t)
    db.session.commit()
    
    # Add leader to team roster
    member = TeamMember(team_id=t.id, user_id=owner_id, role='leader')
    db.session.add(member)
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': f'Echipa {t.name} a fost creată cu succes!',
        'team_id': t.id
    })

@api.route('/v1/team/edit', methods=['POST'])
@csrf.exempt
def mobile_edit_team():
    data = request.get_json()
    if not data or 'tid' not in data:
        return jsonify({'status': 'error', 'message': 'ID-ul echipei lipsește'}), 400
        
    from app.models import Team
    tid = int(data['tid'])
    t = Team.query.get(tid)
    if not t:
        return jsonify({'status': 'error', 'message': 'Echipa nu a fost găsită'}), 404
        
    if 'owner_id' in data and t.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Nu aveți permisiunea de a edita această echipă.'}), 403
        
    if 'description' in data:
        t.description = data['description'].strip()
    if 'social_discord' in data:
        t.social_discord = data['social_discord'].strip()
    if 'social_twitter' in data:
        t.social_twitter = data['social_twitter'].strip()
    if 'social_instagram' in data:
        t.social_instagram = data['social_instagram'].strip()
    if 'country' in data:
        t.country = data['country'].strip()
    if 'platforms' in data:
        val = data['platforms']
        if isinstance(val, list):
            t.platforms = ', '.join(val)
        else:
            t.platforms = val.strip()
            
    db.session.commit()
    return jsonify({
        'status': 'success',
        'message': 'Detaliile echipei au fost actualizate!'
    })

@api.route('/v1/team/invite', methods=['POST'])
@csrf.exempt
def mobile_team_invite():
    data = request.get_json()
    if not data or 'tid' not in data or 'username' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import Team, User, TeamInvite, TeamMember
    tid = int(data['tid'])
    username = data['username'].strip()
    
    t = Team.query.get(tid)
    if not t:
        return jsonify({'status': 'error', 'message': 'Echipa nu există'}), 404
        
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu a fost găsit!'}), 404
        
    if TeamMember.query.filter_by(team_id=tid, user_id=user.id).first():
        return jsonify({'status': 'error', 'message': 'Utilizatorul este deja în echipă!'}), 400
        
    existing_invite = TeamInvite.query.filter_by(team_id=tid, user_id=user.id, status='pending').first()
    if existing_invite:
        return jsonify({'status': 'error', 'message': 'A fost trimisă deja o invitație în așteptare.'}), 400
        
    invite = TeamInvite(team_id=tid, user_id=user.id)
    db.session.add(invite)
    
    from app.main.utils import create_notification
    create_notification(user.id, 'Invitatie in echipa', f'Ai fost invitat in echipa {t.name}.', type='team', action_url=f"/teams/{t.id}")
    
    db.session.commit()
    return jsonify({'status': 'success', 'message': f'Invitația a fost trimisă către {user.username}!'})

@api.route('/v1/team/remove-member', methods=['POST'])
@csrf.exempt
def mobile_team_remove_member():
    data = request.get_json()
    if not data or 'tid' not in data or 'user_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import Team, TeamMember
    tid = int(data['tid'])
    uid = int(data['user_id'])
    
    t = Team.query.get(tid)
    if not t:
        return jsonify({'status': 'error', 'message': 'Echipa nu există'}), 404
        
    if t.owner_id == uid:
        return jsonify({'status': 'error', 'message': 'Nu poți elimina liderul echipei!'}), 400
        
    member = TeamMember.query.filter_by(team_id=tid, user_id=uid).first()
    if not member:
        return jsonify({'status': 'error', 'message': 'Membrul nu este în această echipă'}), 404
        
    db.session.delete(member)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Membrul a fost eliminat din echipă.'})

@api.route('/v1/team/change-role', methods=['POST'])
@csrf.exempt
def mobile_team_change_role():
    data = request.get_json()
    if not data or 'tid' not in data or 'user_id' not in data or 'role' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import Team, TeamMember
    tid = int(data['tid'])
    uid = int(data['user_id'])
    role = data['role'].strip()
    
    t = Team.query.get(tid)
    if not t:
        return jsonify({'status': 'error', 'message': 'Echipa nu există'}), 404
        
    valid_roles = ['Căpitan', 'Jucător', 'Rezervă', 'Coach']
    if role not in valid_roles:
        return jsonify({'status': 'error', 'message': 'Rolul este invalid'}), 400
        
    member = TeamMember.query.filter_by(team_id=tid, user_id=uid).first()
    if not member:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu este în echipă'}), 404
        
    member.role = role
    db.session.commit()
    return jsonify({'status': 'success', 'message': f'Rolul a fost schimbat în {role}!'})


# --- PREDICTIONS MOBILE API ---

@api.route('/v1/predictions/active/<int:uid>', methods=['GET'])
def mobile_predictions_active(uid):
    from app.models import Match, MatchVote
    matches = Match.query.filter(Match.status.in_(['pending', 'live'])).all()
    user_votes = {v.match_id: v for v in MatchVote.query.filter_by(user_id=uid).all()}
    
    data = []
    for m in matches:
        team1_name = m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE')
        team2_name = m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE')
        team1_logo = m.team1.logo_file if m.team1 else (m.user1.avatar_file if m.user1 else None)
        team2_logo = m.team2.logo_file if m.team2 else (m.user2.avatar_file if m.user2 else None)
        
        votes1 = MatchVote.query.filter_by(match_id=m.id, vote_for=1).count()
        votes2 = MatchVote.query.filter_by(match_id=m.id, vote_for=2).count()
        total = votes1 + votes2
        pct1 = int((votes1 / total) * 100) if total > 0 else 50
        pct2 = int((votes2 / total) * 100) if total > 0 else 50
        
        v = user_votes.get(m.id)
        user_pred = {
            'voted': v is not None,
            'vote_for': v.vote_for if v else None,
            'bet_amount': v.bet_amount if v else 0
        }
        
        data.append({
            'id': m.id,
            'tournament_id': m.tournament_id,
            'tournament_name': m.tournament.name,
            'tournament_bg_file': m.tournament.bg_file,
            'tournament_logo': m.tournament.logo_file,
            'tournament_type': m.tournament.type,
            'game': m.tournament.game,
            'round': m.round,
            'status': m.status,
            'team1': {'id': m.team1_id or m.user1_id, 'name': team1_name, 'logo': team1_logo, 'elo': m.team1.elo_rating if m.team1 else (m.user1.elo_rating if m.user1 else 1000)},
            'team2': {'id': m.team2_id or m.user2_id, 'name': team2_name, 'logo': team2_logo, 'elo': m.team2.elo_rating if m.team2 else (m.user2.elo_rating if m.user2 else 1000)},
            'pct1': pct1,
            'pct2': pct2,
            'user_prediction': user_pred
        })
        
    return jsonify({
        'status': 'success',
        'data': data
    })

@api.route('/v1/predict/vote', methods=['POST'])
@csrf.exempt
def mobile_predict_vote():
    data = request.get_json()
    if not data or 'uid' not in data or 'match_id' not in data or 'vote_for' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400
        
    from app.models import User, Match, MatchVote
    uid = int(data['uid'])
    mid = int(data['match_id'])
    vote_for = int(data['vote_for'])
    bet_amount = int(data.get('bet_amount', 0))
    
    if vote_for not in [1, 2]:
        return jsonify({'status': 'error', 'message': 'Opțiune de vot invalidă'}), 400
        
    if bet_amount < 0:
        return jsonify({'status': 'error', 'message': 'Sumă invalidă'}), 400
        
    user = User.query.get(uid)
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu există'}), 404
        
    m = Match.query.get(mid)
    if not m:
        return jsonify({'status': 'error', 'message': 'Meciul nu a fost găsit'}), 404
        
    if m.status == 'finished':
        return jsonify({'status': 'error', 'message': 'Meciul s-a terminat deja!'}), 400
        
    existing = MatchVote.query.filter_by(match_id=mid, user_id=uid).first()
    if existing:
        return jsonify({'status': 'error', 'message': 'Ai plasat deja o predicție pentru acest meci!'}), 400
        
    if bet_amount > 0 and (user.coins or 0) < bet_amount:
        return jsonify({'status': 'error', 'message': 'Nu ai suficiente monede GP!'}), 400
        
    if bet_amount > 0:
        user.coins = (user.coins or 0) - bet_amount
        
    vote = MatchVote(match_id=mid, user_id=uid, vote_for=vote_for, bet_amount=bet_amount)
    db.session.add(vote)
    
    from app.main.utils import add_xp
    add_xp(user.id, 50)
    
    db.session.commit()
    
    votes1 = MatchVote.query.filter_by(match_id=mid, vote_for=1).count()
    votes2 = MatchVote.query.filter_by(match_id=mid, vote_for=2).count()
    total = votes1 + votes2
    pct1 = int((votes1 / total) * 100) if total > 0 else 50
    pct2 = int((votes2 / total) * 100) if total > 0 else 50
    
    return jsonify({
        'status': 'success',
        'message': 'Predicția a fost plasată cu succes!',
        'new_coins': user.coins,
        'pct1': pct1,
        'pct2': pct2
    })

@api.route('/v1/predictions/history/<int:uid>', methods=['GET'])
def mobile_predictions_history(uid):
    from app.models import MatchVote
    votes = MatchVote.query.filter_by(user_id=uid).order_by(MatchVote.created_at.desc()).all()
    
    data = []
    for v in votes:
        m = v.match
        team1_name = m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE')
        team2_name = m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE')
        
        result = 'pending'
        winnings = 0
        if m.status == 'finished':
            winning_vote_for = None
            if m.tournament.type == 'solo':
                if m.winner_user_id == m.user1_id: winning_vote_for = 1
                elif m.winner_user_id == m.user2_id: winning_vote_for = 2
            else:
                if m.winner_id == m.team1_id: winning_vote_for = 1
                elif m.winner_id == m.team2_id: winning_vote_for = 2
                
            if winning_vote_for:
                if v.vote_for == winning_vote_for:
                    result = 'won'
                    winnings = v.bet_amount * 2
                else:
                    result = 'lost'
                    winnings = -v.bet_amount
                    
        data.append({
            'id': v.id,
            'match_id': m.id,
            'tournament_id': m.tournament_id,
            'tournament_name': m.tournament.name,
            'tournament_bg_file': m.tournament.bg_file,
            'tournament_logo': m.tournament.logo_file,
            'tournament_type': m.tournament.type,
            'team1_id': m.team1_id or m.user1_id,
            'team2_id': m.team2_id or m.user2_id,
            'team1_name': team1_name,
            'team2_name': team2_name,
            'score1': m.score1,
            'score2': m.score2,
            'vote_for_name': team1_name if v.vote_for == 1 else team2_name,
            'bet_amount': v.bet_amount,
            'is_resolved': v.is_resolved,
            'result': result,
            'winnings': winnings,
            'created_at': v.created_at.strftime('%Y-%m-%d %H:%M')
        })
        
    return jsonify({
        'status': 'success',
        'data': data
    })



# ─── ORGANIZATIONS MOBILE API ─────────────────────────────
# Adaugate pentru aplicatia mobila (gameplus-mobile). Oglindesc rutele web
# din app/teams/routes.py (list_orgs, create_org, org_detail, edit_org,
# org_add_team, org_add_member, org_remove_member). Autentificarea se face
# prin owner_id (la fel ca /v1/team/edit), fara sesiune Flask.

@api.route('/v1/orgs', methods=['GET'])
def mobile_get_orgs():
    from app.models import Organization
    orgs = Organization.query.order_by(Organization.created_at.desc()).all()
    return jsonify({
        'status': 'success',
        'data': [{
            'id': o.id,
            'name': o.name,
            'description': o.description or '',
            'owner_id': o.owner_id,
            'owner_name': o.owner.username if o.owner else '',
            'logo_file': o.logo_file,
            'banner_file': o.banner_file,
            'team_count': o.teams.count(),
            'member_count': o.members.count(),
            'created_at': o.created_at.strftime('%d.%m.%Y') if o.created_at else ''
        } for o in orgs]
    })


@api.route('/v1/org/<int:oid>', methods=['GET'])
def mobile_get_org_detail(oid):
    from app.models import Organization, Team
    o = Organization.query.get_or_404(oid)

    teams = [{
        'id': t.id,
        'name': t.name,
        'tag': t.tag,
        'game': t.game,
        'logo_file': t.logo_file,
        'member_count': t.members.count()
    } for t in o.teams]

    members = [{
        'id': m.id,                       # id-ul randului OrganizationMember (pt. remove)
        'user_id': m.user.id if m.user else None,
        'username': m.user.username if m.user else '',
        'avatar': m.user.avatar_file if m.user else None,
        'role': m.role
    } for m in o.members if m.user]

    # Echipele neasignate ale vizitatorului (pt. dropdown "Adauga echipa")
    my_unassigned_teams = []
    viewer = request.args.get('viewer', type=int)
    if viewer:
        ut = Team.query.filter_by(owner_id=viewer, organization_id=None).all()
        my_unassigned_teams = [{'id': t.id, 'name': t.name, 'tag': t.tag} for t in ut]

    return jsonify({
        'status': 'success',
        'data': {
            'id': o.id,
            'name': o.name,
            'description': o.description or '',
            'owner_id': o.owner_id,
            'owner_name': o.owner.username if o.owner else '',
            'logo_file': o.logo_file,
            'banner_file': o.banner_file,
            'social_discord': o.social_discord or '',
            'social_instagram': o.social_instagram or '',
            'social_twitter': o.social_twitter or '',
            'social_youtube': o.social_youtube or '',
            'social_facebook': o.social_facebook or '',
            'social_tiktok': o.social_tiktok or '',
            'social_telegram': o.social_telegram or '',
            'created_at': o.created_at.strftime('%d.%m.%Y') if o.created_at else '',
            'teams': teams,
            'members': members,
            'my_unassigned_teams': my_unassigned_teams
        }
    })


@api.route('/v1/org/create', methods=['POST'])
@csrf.exempt
def mobile_create_org():
    data = request.get_json()
    if not data or 'owner_id' not in data or 'name' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Organization, User
    owner_id = int(data['owner_id'])
    name = data['name'].strip()
    description = (data.get('description') or '').strip()

    if not name:
        return jsonify({'status': 'error', 'message': 'Numele organizației este obligatoriu!'}), 400

    if not User.query.get(owner_id):
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu există'}), 404

    if Organization.query.filter_by(name=name).first():
        return jsonify({'status': 'error', 'message': 'O organizație cu acest nume există deja!'}), 400

    o = Organization(name=name, description=description, owner_id=owner_id)
    db.session.add(o)
    db.session.commit()

    return jsonify({'status': 'success', 'message': 'Organizația a fost creată cu succes!', 'org_id': o.id})


@api.route('/v1/org/edit', methods=['POST'])
@csrf.exempt
def mobile_edit_org():
    data = request.get_json()
    if not data or 'oid' not in data:
        return jsonify({'status': 'error', 'message': 'ID-ul organizației lipsește'}), 400

    from app.models import Organization
    o = Organization.query.get(int(data['oid']))
    if not o:
        return jsonify({'status': 'error', 'message': 'Organizația nu a fost găsită'}), 404

    if 'owner_id' in data and o.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Nu aveți permisiunea de a edita această organizație.'}), 403

    if 'name' in data:
        new_name = data['name'].strip()
        if not new_name:
            return jsonify({'status': 'error', 'message': 'Numele organizației este obligatoriu!'}), 400
        existing = Organization.query.filter_by(name=new_name).first()
        if existing and existing.id != o.id:
            return jsonify({'status': 'error', 'message': 'O organizație cu acest nume există deja!'}), 400
        o.name = new_name

    if 'description' in data:
        o.description = (data['description'] or '').strip()
    for field in ['social_discord', 'social_instagram', 'social_twitter',
                  'social_youtube', 'social_facebook', 'social_tiktok', 'social_telegram']:
        if field in data:
            setattr(o, field, (data[field] or '').strip())

    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Organizația a fost actualizată!'})


@api.route('/v1/org/add-team', methods=['POST'])
@csrf.exempt
def mobile_org_add_team():
    data = request.get_json()
    if not data or 'oid' not in data or 'team_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Organization, Team
    o = Organization.query.get(int(data['oid']))
    if not o:
        return jsonify({'status': 'error', 'message': 'Organizația nu există'}), 404

    if 'owner_id' in data and o.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Nu aveți permisiunea.'}), 403

    t = Team.query.get(int(data['team_id']))
    if not t:
        return jsonify({'status': 'error', 'message': 'Echipa nu există'}), 404

    if 'owner_id' in data and t.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Poți adăuga doar echipele tale.'}), 403

    t.organization_id = o.id
    db.session.commit()
    return jsonify({'status': 'success', 'message': f'Echipa {t.name} a fost adăugată în organizație!'})


@api.route('/v1/org/add-member', methods=['POST'])
@csrf.exempt
def mobile_org_add_member():
    data = request.get_json()
    if not data or 'oid' not in data or 'username' not in data or 'role' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Organization, OrganizationMember, User
    o = Organization.query.get(int(data['oid']))
    if not o:
        return jsonify({'status': 'error', 'message': 'Organizația nu există'}), 404

    if 'owner_id' in data and o.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Nu aveți permisiunea.'}), 403

    username = data['username'].strip()
    role = data['role'].strip()
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu a fost găsit!'}), 404

    if OrganizationMember.query.filter_by(organization_id=o.id, user_id=user.id).first():
        return jsonify({'status': 'error', 'message': 'Acest utilizator este deja membru în staff!'}), 400

    member = OrganizationMember(organization_id=o.id, user_id=user.id, role=role)
    db.session.add(member)
    db.session.commit()
    return jsonify({'status': 'success', 'message': f'{username} a fost adăugat în staff ca {role}!'})


@api.route('/v1/org/remove-member', methods=['POST'])
@csrf.exempt
def mobile_org_remove_member():
    data = request.get_json()
    if not data or 'oid' not in data or 'member_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Organization, OrganizationMember
    o = Organization.query.get(int(data['oid']))
    if not o:
        return jsonify({'status': 'error', 'message': 'Organizația nu există'}), 404

    if 'owner_id' in data and o.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Nu aveți permisiunea.'}), 403

    member = OrganizationMember.query.get(int(data['member_id']))
    if not member or member.organization_id != o.id:
        return jsonify({'status': 'error', 'message': 'Membrul nu a fost găsit în staff'}), 404

    db.session.delete(member)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Membrul a fost eliminat din staff!'})


# ─── SCRIMS MOBILE API ────────────────────────────────────
# Adaugate pentru aplicatia mobila. Oglindesc app/scrims/routes.py.
# Un "scrim" = anunt de meci de antrenament: o echipa il posteaza, alta il accepta.
# Autentificare prin owner_id (echipa trebuie sa apartina userului).

@api.route('/v1/user/<int:uid>/owned-teams', methods=['GET'])
def mobile_user_owned_teams(uid):
    """Echipele al caror owner este userul (pt. postare/acceptare scrim)."""
    from app.models import Team
    teams = Team.query.filter_by(owner_id=uid).order_by(Team.name).all()
    return jsonify({
        'status': 'success',
        'data': [{
            'id': t.id,
            'name': t.name,
            'tag': t.tag,
            'game': t.game,
            'logo_file': t.logo_file
        } for t in teams]
    })


def _scrim_to_dict(s):
    return {
        'id': s.id,
        'game': s.game,
        'rank_level': s.rank_level or 'Orice nivel',
        'status': s.status,
        'created_at': s.created_at.strftime('%Y-%m-%d %H:%M') if s.created_at else '',
        'team_id': s.team_id,
        'team_name': s.team.name if s.team else '',
        'team_tag': s.team.tag if s.team else '',
        'team_logo': s.team.logo_file if s.team else None,
        'team_owner_id': s.team.owner_id if s.team else None,
        'team_elo': (s.team.elo_rating or 1000) if s.team else 1000,
        'accepted_by_team_id': s.accepted_by_team_id,
        'accepted_team_name': s.accepted_team.name if s.accepted_team else None,
    }


@api.route('/v1/scrims', methods=['GET'])
def mobile_get_scrims():
    """Lista scrim-urilor deschise (cele mai noi primele)."""
    from app.models import Scrim
    scrims = Scrim.query.filter_by(status='open').order_by(Scrim.created_at.desc()).all()
    return jsonify({'status': 'success', 'data': [_scrim_to_dict(s) for s in scrims]})


@api.route('/v1/scrims/create', methods=['POST'])
@csrf.exempt
def mobile_create_scrim():
    data = request.get_json()
    if not data or 'owner_id' not in data or 'team_id' not in data or 'game' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Scrim, Team
    owner_id = int(data['owner_id'])
    team = Team.query.get(int(data['team_id']))
    if not team:
        return jsonify({'status': 'error', 'message': 'Echipa nu există'}), 404

    if team.owner_id != owner_id:
        return jsonify({'status': 'error', 'message': 'Nu poți posta un scrim pentru această echipă!'}), 403

    game = data['game'].strip()
    rank_level = (data.get('rank_level') or 'Orice nivel').strip() or 'Orice nivel'

    scrim = Scrim(team_id=team.id, game=game, rank_level=rank_level)
    db.session.add(scrim)
    db.session.commit()

    return jsonify({'status': 'success', 'message': 'Anunțul pentru Scrim a fost postat!', 'scrim_id': scrim.id})


@api.route('/v1/scrims/<int:sid>/accept', methods=['POST'])
@csrf.exempt
def mobile_accept_scrim(sid):
    data = request.get_json()
    if not data or 'owner_id' not in data or 'my_team_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Scrim, Team
    scrim = Scrim.query.get(sid)
    if not scrim:
        return jsonify({'status': 'error', 'message': 'Scrim-ul nu există'}), 404

    if scrim.status != 'open':
        return jsonify({'status': 'error', 'message': 'Acest scrim nu mai este disponibil.'}), 400

    owner_id = int(data['owner_id'])
    my_team = Team.query.get(int(data['my_team_id']))
    if not my_team or my_team.owner_id != owner_id:
        return jsonify({'status': 'error', 'message': 'Acțiune nepermisă.'}), 403

    if my_team.id == scrim.team_id:
        return jsonify({'status': 'error', 'message': 'Nu poți accepta propriul scrim!'}), 400

    scrim.status = 'accepted'
    scrim.accepted_by_team_id = my_team.id

    from app.main.utils import create_notification
    if scrim.team:
        create_notification(
            scrim.team.owner_id,
            'Scrim acceptat',
            f'Echipa {my_team.name} a acceptat provocarea la Scrim.',
            type='scrim',
            action_url='/scrims/'
        )

    db.session.commit()
    return jsonify({
        'status': 'success',
        'message': f'Ai acceptat scrim-ul! Poți discuta acum cu echipa {scrim.team.name if scrim.team else ""}.'
    })


@api.route('/v1/scrims/<int:sid>/cancel', methods=['POST'])
@csrf.exempt
def mobile_cancel_scrim(sid):
    data = request.get_json()
    if not data or 'owner_id' not in data:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Scrim
    scrim = Scrim.query.get(sid)
    if not scrim:
        return jsonify({'status': 'error', 'message': 'Scrim-ul nu există'}), 404

    if not scrim.team or scrim.team.owner_id != int(data['owner_id']):
        return jsonify({'status': 'error', 'message': 'Poți anula doar propriile scrim-uri.'}), 403

    scrim.status = 'cancelled'
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Scrim-ul a fost anulat.'})


# ─── MAP VETO MOBILE API ──────────────────────────────────
# Veto interactiv de harti (pick/ban) pentru aplicatia mobila. Oglindeste rutele
# web din app/tournaments/routes.py (map_veto, map_veto_action, map_veto_timeout)
# si emite acelasi event SocketIO 'vetoUpdate' in camera 'match_<id>', astfel
# incat web + mobile sunt sincronizate live. Autentificare prin uid.

def _mobile_is_match_captain(match, uid):
    """(is_captain, my_team_id) — userul e lider/capitan la una din echipele meciului."""
    from app.models import TeamMember
    if not uid:
        return (False, None)
    for team_id in (match.team1_id, match.team2_id):
        if not team_id:
            continue
        mem = TeamMember.query.filter_by(team_id=team_id, user_id=uid).first()
        if mem and mem.role in ('leader', 'captain'):
            return (True, team_id)
    return (False, None)


def _veto_full_state(m, uid=None):
    """veto_state() imbogatit cu nume/logo echipe, harti selectate si rolul userului."""
    state = m.veto_state()
    state['team1_name'] = m.team1.name if m.team1 else 'Echipa 1'
    state['team2_name'] = m.team2.name if m.team2 else 'Echipa 2'
    state['team1_tag'] = m.team1.tag if m.team1 else ''
    state['team2_tag'] = m.team2.tag if m.team2 else ''
    state['team1_logo'] = m.team1.logo_file if m.team1 else None
    state['team2_logo'] = m.team2.logo_file if m.team2 else None
    state['selected_maps'] = m.veto_selected_maps()
    if uid is not None:
        is_cap, my_team = _mobile_is_match_captain(m, uid)
        state['is_captain'] = is_cap
        state['my_team_id'] = my_team
    return state


@api.route('/v1/match/<int:mid>/veto', methods=['GET'])
def mobile_get_veto(mid):
    m = Match.query.get_or_404(mid)
    if not m.team1_id or not m.team2_id:
        return jsonify({'status': 'error', 'message': 'Veto-ul e disponibil doar după ce ambele echipe sunt stabilite.'}), 400
    if not m.veto_map_pool():
        return jsonify({'status': 'error', 'message': 'Acest turneu nu are un map pool definit.'}), 400

    uid = request.args.get('uid', type=int)
    return jsonify({'status': 'success', 'data': _veto_full_state(m, uid)})


@api.route('/v1/match/<int:mid>/veto/action', methods=['POST'])
@csrf.exempt
def mobile_veto_action(mid):
    from app.models import MapVeto
    from app import socketio

    data = request.get_json() or {}
    uid = data.get('uid')
    map_name = (data.get('map_name') or '').strip()

    m = Match.query.get_or_404(mid)

    is_captain, my_team_id = _mobile_is_match_captain(m, uid)
    if not is_captain:
        return jsonify({'status': 'error', 'message': 'Doar căpitanii pot face veto.'}), 403

    if m.veto_is_complete():
        return jsonify({'status': 'error', 'message': 'Veto-ul s-a încheiat deja.'}), 400

    current_team = m.veto_current_team_id()
    if my_team_id != current_team:
        return jsonify({'status': 'error', 'message': 'Nu e rândul echipei tale.'}), 403

    if map_name not in m.veto_available_maps():
        return jsonify({'status': 'error', 'message': 'Harta nu este disponibilă.'}), 400

    step = m.veto_done_steps()
    action = m.veto_current_action()
    veto = MapVeto(match_id=m.id, step=step, action=action, map_name=map_name, team_id=current_team)
    db.session.add(veto)
    db.session.commit()

    # Decider automat daca a ramas o singura harta
    if m.veto_is_complete():
        remaining = m.veto_available_maps()
        if remaining:
            decider = MapVeto(match_id=m.id, step=len(m.VETO_SEQUENCE), action='decider',
                              map_name=remaining[0], team_id=None)
            db.session.add(decider)
            db.session.commit()

    new_state = _veto_full_state(m)
    socketio.emit('vetoUpdate', new_state, to=f'match_{m.id}')
    return jsonify({'status': 'success', 'data': _veto_full_state(m, uid)})


@api.route('/v1/match/<int:mid>/veto/timeout', methods=['POST'])
@csrf.exempt
def mobile_veto_timeout(mid):
    from app.models import MapVeto
    from app import socketio

    data = request.get_json() or {}
    uid = data.get('uid')
    m = Match.query.get_or_404(mid)

    is_captain, _ = _mobile_is_match_captain(m, uid)
    if not is_captain:
        return jsonify({'status': 'error', 'message': 'Neautorizat.'}), 403

    if m.veto_is_complete():
        return jsonify({'status': 'success', 'data': _veto_full_state(m, uid)})

    available = m.veto_available_maps()
    if not available:
        return jsonify({'status': 'success', 'data': _veto_full_state(m, uid)})

    step = m.veto_done_steps()
    action = m.veto_current_action()
    current_team = m.veto_current_team_id()
    veto = MapVeto(match_id=m.id, step=step, action=action, map_name=available[0], team_id=current_team)
    db.session.add(veto)
    db.session.commit()

    if m.veto_is_complete():
        remaining = m.veto_available_maps()
        if remaining:
            decider = MapVeto(match_id=m.id, step=len(m.VETO_SEQUENCE), action='decider',
                              map_name=remaining[0], team_id=None)
            db.session.add(decider)
            db.session.commit()

    new_state = _veto_full_state(m)
    new_state['auto'] = True
    socketio.emit('vetoUpdate', new_state, to=f'match_{m.id}')
    return jsonify({'status': 'success', 'data': _veto_full_state(m, uid)})


# ─── HOME (AGGREGATOR) MOBILE API ─────────────────────────
# Un singur apel pentru ecranul Home: quick-stats user, meciuri live/recente,
# turnee cu înscrieri deschise, top jucători și nr. notificări necitite.

def _match_brief(m):
    return {
        'id': m.id,
        'team1': m.team1.name if m.team1 else (m.user1.username if m.user1 else 'BYE'),
        'team2': m.team2.name if m.team2 else (m.user2.username if m.user2 else 'BYE'),
        'team1_logo': (m.team1.logo_file if m.team1 else (m.user1.avatar_file if m.user1 else None)),
        'team2_logo': (m.team2.logo_file if m.team2 else (m.user2.avatar_file if m.user2 else None)),
        'score1': m.score1,
        'score2': m.score2,
        'status': m.status,
        'tournament': m.tournament.name if m.tournament else '',
        'game': m.tournament.game if m.tournament else '',
        'round': m.round,
    }


@api.route('/v1/home/<int:uid>', methods=['GET'])
def mobile_home(uid):
    from app.models import User, Match, Tournament, Notification

    user = User.query.get_or_404(uid)

    wins = user.wins or 0
    losses = user.losses or 0
    matches_played = wins + losses
    win_rate = int(wins / matches_played * 100) if matches_played > 0 else 0

    # Meciuri live + recente
    live = Match.query.filter_by(status='live').order_by(Match.created_at.desc()).limit(5).all()
    recent = Match.query.order_by(Match.created_at.desc()).limit(6).all()

    # Turnee cu înscrieri deschise
    open_tours = (Tournament.query
                  .filter_by(status='registration')
                  .order_by(Tournament.created_at.desc())
                  .limit(5).all())

    # Top jucători (după GP)
    top = User.query.order_by(User.coins.desc()).limit(5).all()

    # Notificări necitite
    try:
        unread = Notification.query.filter_by(user_id=uid, is_read=False).count()
    except Exception:
        unread = 0

    return jsonify({
        'status': 'success',
        'data': {
            'user': {
                'id': user.id,
                'username': user.username,
                'avatar': user.avatar_file,
                'level': user.level,
                'xp': user.xp or 0,
                'xp_for_next': (user.level or 1) * 500,
                'coins': user.coins or 0,
                'elo_rating': user.elo_rating or 1000,
                'wins': wins,
                'losses': losses,
                'matches_played': matches_played,
                'win_rate': win_rate,
                'current_win_streak': user.current_win_streak or 0,
                'trophies': user.trophies_count or 0,
            },
            'unread_notifications': unread,
            'live_matches': [_match_brief(m) for m in live],
            'recent_matches': [_match_brief(m) for m in recent],
            'open_tournaments': [{
                'id': t.id,
                'name': t.name,
                'game': t.game,
                'participants': t.participant_count(),
                'max_teams': t.max_teams,
                'prize_pool': t.prize_pool,
                'currency': t.currency,
                'logo': t.logo_file,
                'date': t.start_date.strftime('%Y-%m-%d %H:%M') if t.start_date else None,
            } for t in open_tours],
            'top_players': [{
                'id': u.id,
                'username': u.username,
                'avatar': u.avatar_file,
                'coins': u.coins or 0,
                'level': u.level,
            } for u in top],
        }
    })


# ─── NOTIFICATIONS MOBILE API ─────────────────────────────
# Centru de notificări pentru aplicația mobilă: notificări generale + cereri de
# prietenie + invitații de echipă + provocări (challenges) în așteptare.

@api.route('/v1/notifications/<int:uid>', methods=['GET'])
def mobile_notifications(uid):
    from app.models import Notification, Friendship, TeamInvite, Challenge, User

    notifs = (Notification.query.filter_by(user_id=uid)
              .order_by(Notification.created_at.desc()).limit(30).all())
    frs = Friendship.query.filter_by(friend_id=uid, status='pending').all()
    invs = TeamInvite.query.filter_by(user_id=uid, status='pending', type='invite').all()
    chals = (Challenge.query.filter_by(receiver_id=uid, status='pending')
             .order_by(Challenge.created_at.desc()).all())

    unread = Notification.query.filter_by(user_id=uid, is_read=False).count()

    friend_requests = []
    for f in frs:
        requester = f.user  # cel care a trimis cererea (user_id)
        if requester:
            friend_requests.append({'id': f.id, 'username': requester.username, 'avatar': requester.avatar_file})

    team_invites = []
    for i in invs:
        if i.team:
            team_invites.append({'id': i.id, 'team_name': i.team.name, 'team_tag': i.team.tag})

    challenges = []
    for c in chals:
        sender = User.query.get(c.sender_id)
        challenges.append({
            'id': c.id,
            'sender_name': sender.username if sender else 'Necunoscut',
            'game': c.game,
            'wager': 0,
            'message': c.message,
        })

    return jsonify({
        'status': 'success',
        'data': {
            'notifications': [{
                'id': n.id, 'title': n.title, 'message': n.message, 'type': n.type,
                'action_url': n.action_url, 'is_read': n.is_read,
                'created_at': n.created_at.strftime('%Y-%m-%d %H:%M') if n.created_at else ''
            } for n in notifs],
            'friend_requests': friend_requests,
            'team_invites': team_invites,
            'challenges': challenges,
            'unread': unread,
        }
    })


@api.route('/v1/notifications/read', methods=['POST'])
@csrf.exempt
def mobile_notifications_read():
    data = request.get_json() or {}
    uid = data.get('uid')
    if not uid:
        return jsonify({'status': 'error', 'message': 'uid lipsește'}), 400
    from app.models import Notification
    Notification.query.filter_by(user_id=int(uid), is_read=False).update({'is_read': True})
    db.session.commit()
    return jsonify({'status': 'success'})


@api.route('/v1/friend_requests/respond', methods=['POST'])
@csrf.exempt
def mobile_respond_friend_request():
    data = request.get_json() or {}
    rid = data.get('request_id')
    action = data.get('action')
    uid = data.get('uid')
    if not rid or action not in ('accept', 'decline', 'reject'):
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import Friendship, Notification
    req = Friendship.query.get(rid)
    if not req:
        return jsonify({'status': 'error', 'message': 'Cererea nu există'}), 404
    if uid and req.friend_id != int(uid):
        return jsonify({'status': 'error', 'message': 'Nu ai permisiunea.'}), 403

    if action == 'accept':
        req.status = 'accepted'
        recipient = req.friend
        notif = Notification(
            user_id=req.user_id,
            title='Cerere de prietenie acceptată',
            message=f'{recipient.username if recipient else "Cineva"} a acceptat cererea ta de prietenie.',
            type='success'
        )
        db.session.add(notif)
        msg = 'Cerere acceptată!'
    else:
        db.session.delete(req)
        msg = 'Cererea a fost ștearsă.'

    db.session.commit()
    return jsonify({'status': 'success', 'message': msg})


@api.route('/v1/team_invites/respond', methods=['POST'])
@csrf.exempt
def mobile_respond_team_invite():
    data = request.get_json() or {}
    iid = data.get('invite_id')
    action = data.get('action')
    uid = data.get('uid')
    if not iid or action not in ('accept', 'decline', 'reject'):
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    from app.models import TeamInvite, TeamMember
    invite = TeamInvite.query.get(iid)
    if not invite:
        return jsonify({'status': 'error', 'message': 'Invitația nu există'}), 404
    if uid and invite.user_id != int(uid):
        return jsonify({'status': 'error', 'message': 'Nu ai permisiunea.'}), 403

    if action == 'accept':
        team = invite.team
        existing = TeamMember.query.filter_by(team_id=invite.team_id, user_id=invite.user_id).first()
        if not existing:
            if team.can_add_starter():
                role = 'player'
            elif team.can_add_sub():
                role = 'sub'
            else:
                return jsonify({'status': 'error', 'message': f'Echipa {team.name} are roster-ul complet.'}), 400
            invite.status = 'accepted'
            db.session.add(TeamMember(team_id=invite.team_id, user_id=invite.user_id, role=role))
        else:
            invite.status = 'accepted'
        msg = f'Ai intrat în echipa {invite.team.name}!'
    else:
        invite.status = 'rejected'
        msg = 'Invitație refuzată.'

    db.session.commit()
    return jsonify({'status': 'success', 'message': msg})


# ─── SOCIAL: CĂUTARE + ADĂUGARE PRIETENI ──────────────────

@api.route('/v1/users/search', methods=['GET'])
def mobile_search_users():
    """Caută utilizatori după username. Întoarce relația cu viewer-ul (uid)."""
    from app.models import User, Friendship

    q = (request.args.get('q') or '').strip()
    uid = request.args.get('uid', type=int)
    if len(q) < 2:
        return jsonify({'status': 'success', 'data': []})

    query = User.query.filter(User.username.ilike(f'%{q}%'))
    if uid:
        query = query.filter(User.id != uid)
    users = query.limit(20).all()

    # Relațiile existente ale viewer-ului (o singură interogare)
    relations = {}
    if uid:
        fs = Friendship.query.filter(
            (Friendship.user_id == uid) | (Friendship.friend_id == uid)
        ).all()
        for f in fs:
            other = f.friend_id if f.user_id == uid else f.user_id
            if f.status == 'accepted':
                relations[other] = 'friends'
            elif f.status == 'pending':
                relations[other] = 'pending_sent' if f.user_id == uid else 'pending_received'

    return jsonify({
        'status': 'success',
        'data': [{
            'id': u.id,
            'username': u.username,
            'avatar': u.avatar_file,
            'level': u.level,
            'relation': relations.get(u.id, 'none'),
        } for u in users]
    })


@api.route('/v1/friends/add', methods=['POST'])
@csrf.exempt
def mobile_add_friend():
    """Trimite o cerere de prietenie (Friendship pending) + notificare."""
    from app.models import User, Friendship, Notification

    data = request.get_json() or {}
    uid = data.get('uid')
    target_id = data.get('target_id')
    if not uid or not target_id:
        return jsonify({'status': 'error', 'message': 'Date incomplete'}), 400

    uid = int(uid)
    target_id = int(target_id)
    if uid == target_id:
        return jsonify({'status': 'error', 'message': 'Nu te poți adăuga pe tine însuți.'}), 400

    target = User.query.get(target_id)
    if not target:
        return jsonify({'status': 'error', 'message': 'Utilizatorul nu există'}), 404

    # Există deja o relație în orice direcție?
    existing = Friendship.query.filter(
        ((Friendship.user_id == uid) & (Friendship.friend_id == target_id)) |
        ((Friendship.user_id == target_id) & (Friendship.friend_id == uid))
    ).first()
    if existing:
        if existing.status == 'accepted':
            return jsonify({'status': 'error', 'message': 'Sunteți deja prieteni.'}), 400
        return jsonify({'status': 'error', 'message': 'Există deja o cerere în așteptare.'}), 400

    fr = Friendship(user_id=uid, friend_id=target_id, status='pending')
    db.session.add(fr)

    sender = User.query.get(uid)
    notif = Notification(
        user_id=target_id,
        title='Cerere de prietenie',
        message=f'{sender.username if sender else "Cineva"} ți-a trimis o cerere de prietenie.',
        type='friend_request'
    )
    db.session.add(notif)
    db.session.commit()

    return jsonify({'status': 'success', 'message': 'Cerere de prietenie trimisă!'})


# ─── CONVERSATIONS (lista chat-uri pentru tab-ul Mesaje) ───

@api.route('/v1/conversations/<int:uid>', methods=['GET'])
def mobile_conversations(uid):
    from app.models import DirectMessage, User
    import datetime

    User.query.get_or_404(uid)

    msgs = DirectMessage.query.filter(
        (DirectMessage.sender_id == uid) | (DirectMessage.receiver_id == uid)
    ).order_by(DirectMessage.created_at.desc()).all()

    now = datetime.datetime.now(datetime.timezone.utc)
    seen_partners = {}
    order = []
    for m in msgs:
        partner_id = m.receiver_id if m.sender_id == uid else m.sender_id
        if partner_id not in seen_partners:
            seen_partners[partner_id] = m  # primul = cel mai recent (ordonat desc)
            order.append(partner_id)

    data = []
    for pid in order:
        partner = User.query.get(pid)
        if not partner:
            continue
        last = seen_partners[pid]
        unread = DirectMessage.query.filter_by(sender_id=pid, receiver_id=uid, is_read=False).count()

        is_online = False
        if partner.last_seen:
            ls = partner.last_seen
            if ls.tzinfo is None:
                ls = ls.replace(tzinfo=datetime.timezone.utc)
            if (now - ls).total_seconds() < 300:
                is_online = True

        data.append({
            'friend_id': partner.id,
            'username': partner.username,
            'avatar': partner.avatar_file,
            'is_online': is_online,
            'last_message': last.message,
            'last_from_me': last.sender_id == uid,
            'last_time': last.created_at.strftime('%H:%M') if last.created_at else '',
            'unread': unread,
        })

    return jsonify({'status': 'success', 'data': data})


# ─── GAMES / STATS / PLATFORM-INFO (ecrane info mobile) ────
# Reparare: GamesHub, Partnerships și PlatformInfo cereau /v1/games, /v1/stats,
# /v1/home (inexistente). Le expunem aici.

_FA6_TO_FA5 = {
    'crosshairs': 'crosshairs', 'bolt': 'bolt', 'shield-halved': 'shield-alt',
    'futbol': 'futbol', 'gun': 'crosshairs', 'dragon': 'dragon',
    'person-running': 'running', 'fort-awesome': 'gamepad', 'mobile-screen': 'mobile-alt',
    'crown': 'crown', 'car': 'car', 'star': 'star',
}

def _fa5_icon(fa6):
    # 'fa-solid fa-crosshairs' / 'fa-brands fa-fort-awesome' -> nume FA5
    parts = (fa6 or '').split()
    name = parts[-1].replace('fa-', '') if parts else ''
    return _FA6_TO_FA5.get(name, 'gamepad')


@api.route('/v1/games', methods=['GET'])
def mobile_games():
    from app.games_config import GAMES
    from app.models import Team, Tournament
    data = []
    for key, g in GAMES.items():
        data.append({
            'id': key,
            'name': g['name'],
            'color': g['color'],
            'icon': _fa5_icon(g.get('icon')),
            'desc': g.get('desc', ''),
            'teams': Team.query.filter_by(game=key).count(),
            'tournaments': Tournament.query.filter_by(game=key).count(),
        })
    return jsonify({'status': 'success', 'data': data})


@api.route('/v1/stats', methods=['GET'])
def mobile_platform_stats():
    from app.models import User, Team, Tournament, Match
    return jsonify({
        'status': 'success',
        'data': {
            'users': User.query.count(),
            'teams': Team.query.count(),
            'tournaments': Tournament.query.count(),
            'matches': Match.query.count(),
        }
    })


def _time_ago(dt):
    import datetime
    if not dt:
        return ''
    now = datetime.datetime.now(datetime.timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    secs = (now - dt).total_seconds()
    if secs < 60:
        return 'acum'
    if secs < 3600:
        return f'acum {int(secs // 60)} min'
    if secs < 86400:
        return f'acum {int(secs // 3600)} h'
    return f'acum {int(secs // 86400)} zile'


@api.route('/v1/platform-info', methods=['GET'])
def mobile_platform_info():
    from app.models import User, Activity

    # Hall of Fame: top 3 jucători după trofee, apoi după GP
    top = User.query.order_by(User.trophies_count.desc(), User.coins.desc()).limit(3).all()
    hall_of_fame = [{
        'username': u.username,
        'avatar': u.avatar_file,
        'trophies': u.trophies_count or 0,
        'level': u.level,
    } for u in top]

    # Feed de activitate recentă
    acts = Activity.query.order_by(Activity.created_at.desc()).limit(15).all()
    activities = [{
        'id': a.id,
        'message': a.message,
        'icon': a.icon,
        'time_ago': _time_ago(a.created_at),
    } for a in acts]

    return jsonify({
        'status': 'success',
        'data': {
            'sponsors': [],          # nu există model de sponsori la nivel de platformă
            'hall_of_fame': hall_of_fame,
            'activities': activities,
        }
    })


# ─── CHAT ASSETS (emoji & stickere) ───────────────────────

@api.route('/v1/chat/assets/<int:uid>', methods=['GET'])
def mobile_chat_assets(uid):
    from app.models import User
    from app.chat_assets import get_user_chat_assets, STICKER_MAP
    import json

    user = User.query.get_or_404(uid)
    try:
        purchased = json.loads(user.purchased_items or '[]')
    except (json.JSONDecodeError, TypeError, ValueError):
        purchased = []

    assets = get_user_chat_assets(purchased)
    return jsonify({
        'status': 'success',
        'data': {
            'emojis': assets['emojis'],
            'stickers': assets['stickers'],   # [{code, emoji}]
            'sticker_map': STICKER_MAP,       # cod -> emoji (pt. randare orice sticker primit)
        }
    })
