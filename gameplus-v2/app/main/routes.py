from datetime import datetime, timezone
from flask import render_template, abort, redirect, url_for, flash, session
from flask_login import current_user, login_required
from app.main import main
from app.models import Tournament, Match, User, Team, Friendship, TeamInvite, RecruitmentPost, TeamMember
from sqlalchemy.orm import selectinload
from app import db
import json
import logging

logger = logging.getLogger(__name__)


def _db_commit(context='operațiune'):
    """
    Încearcă db.session.commit(). La eroare face rollback și loghează.
    Returnează True la succes, False la eroare.

    Folosire:
        if not _db_commit('salvare profil'):
            flash('Eroare la salvare. Încearcă din nou.', 'danger')
            return redirect(...)
    """
    try:
        db.session.commit()
        return True
    except Exception as exc:
        db.session.rollback()
        logger.error('DB commit eșuat [%s]: %s', context, exc, exc_info=True)
        return False

from app.games_config import GAMES
from app.shop.routes import SHOP_ITEMS, SHOP_CATEGORIES


COUNTRIES = {
    'MD': {'name': 'Moldova', 'flag': '🇲🇩'},
    'RO': {'name': 'România', 'flag': '🇷🇴'},
    'UA': {'name': 'Ucraina', 'flag': '🇺🇦'},
    'PL': {'name': 'Polonia', 'flag': '🇵🇱'},
    'DE': {'name': 'Germania', 'flag': '🇩🇪'},
    'GB': {'name': 'Marea Britanie', 'flag': '🇬🇧'},
    'US': {'name': 'SUA', 'flag': '🇺🇸'},
    'FR': {'name': 'Franța', 'flag': '🇫🇷'},
    'INT': {'name': 'Internațional', 'flag': '🌍'}
}

@main.before_app_request
def check_daily_reward():
    from flask import request as req, session as flask_session
    from flask_login import current_user

    # ── Pasul 1: skip rapid fără niciun cost ────────────────────────────────
    # Ignorăm static, API, socket — nu are sens să verificăm acolo
    path = req.path
    if path.startswith(('/static', '/api', '/socket.io')):
        return

    if not current_user.is_authenticated:
        return

    # ── Pasul 2: guard bazat pe session Flask (in-memory, zero DB) ──────────
    # Stocăm în sesiunea cookie data ultimei recompense ca string 'YYYY-MM-DD'.
    # Dacă key-ul există și e de azi → ieșim imediat, fără niciun query DB.
    today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    if flask_session.get('daily_reward_date') == today_str:
        return

    # ── Pasul 3: verificare DB — rulează o singură dată pe zi per user ───────
    # Ajungem aici doar dacă sesiunea nu are flag-ul de azi.
    # Comparăm cu DB pentru a fi corecți chiar dacă sesiunea a expirat/
    # utilizatorul s-a logat de pe alt browser.
    now = datetime.now(timezone.utc)
    already_rewarded = (
        current_user.last_login_reward_at is not None
        and current_user.last_login_reward_at.date() >= now.date()
    )

    if already_rewarded:
        # DB spune că recompensa a fost dată azi — actualizăm și sesiunea
        # ca să nu mai ajungem la DB pentru restul zilei
        flask_session['daily_reward_date'] = today_str
        return

    # ── Pasul 4: acordăm recompensa (o singură dată pe zi) ──────────────────
    from app.models import Notification
    current_user.last_login_reward_at = now
    current_user.coins = (current_user.coins or 0) + 100
    n = Notification(
        user_id=current_user.id,
        title='Recompensa Zilnica!',
        message='Ai primit 100 XP si 100 GP pentru logarea de astazi!',
        type='info',
        action_url='/shop'
    )
    db.session.add(n)

    if _db_commit('recompensa zilnica'):
        # Setăm flag-ul în sesiune — de acum încolo pasul 2 preia controlul
        flask_session['daily_reward_date'] = today_str
        from app.main.utils import add_xp
        add_xp(current_user.id, 100)


from flask import request
from app.main.utils import save_avatar, save_banner

@main.app_context_processor
def inject_translations():
    from flask_login import current_user
    from app.models import DirectMessage
    
    unread_messages = 0
    if current_user.is_authenticated:
        unread_messages = DirectMessage.query.filter_by(receiver_id=current_user.id, is_read=False).count()
        
    return {
        'unread_messages': unread_messages
    }


@main.route('/service-worker.js')
def service_worker():
    import os
    from flask import current_app, send_from_directory
    return send_from_directory(os.path.join(current_app.root_path, 'static', 'js'), 'service-worker.js')

@main.route('/offline')
def offline():
    return render_template('offline.html')

@main.route('/')
def index():
    recent_tournaments = Tournament.query.order_by(Tournament.created_at.desc()).limit(6).all()
    live_matches = Match.query.filter_by(status='live').limit(4).all()
    stats = {
        'users':       User.query.count(),
        'tournaments': Tournament.query.count(),
        'teams':       Team.query.count(),
        'matches':     Match.query.filter_by(status='finished').count(),
    }
    top_players = User.query.order_by(User.elo_rating.desc(), User.wins.desc()).limit(5).all()
    recent_champions = User.query.filter(User.badges != None, User.badges != '').limit(5).all()
    
    import json
    import os
    from flask import current_app
    sponsors_path = os.path.join(current_app.root_path, 'sponsors.json')
    sponsors = []
    if os.path.exists(sponsors_path):
        with open(sponsors_path, 'r', encoding='utf-8') as f:
            sponsors = json.load(f)
            
    from app.models import Activity
    activities = Activity.query.order_by(Activity.created_at.desc()).limit(10).all()
            
    return render_template('index.html',
                           tournaments=recent_tournaments,
                           live_matches=live_matches,
                           stats=stats,
                           top_players=top_players,
                           recent_champions=recent_champions,
                           games=GAMES,
                           sponsors=sponsors,
                           activities=activities)



@main.route('/team-finder')
@login_required
def team_finder():
    from flask import request
    post_type = request.args.get('post_type')
    game = request.args.get('game')
    role = request.args.get('role')
    
    query = RecruitmentPost.query
    
    if post_type and post_type != 'all':
        query = query.filter_by(post_type=post_type)
    if game and game != 'all':
        query = query.filter_by(game=game)
    if role and role != 'all':
        # Matching role partially or completely
        if role == 'Sniper':
            query = query.filter(RecruitmentPost.role.ilike('%Sniper%') | RecruitmentPost.role.ilike('%AWP%'))
        elif role == 'IGL':
            query = query.filter(RecruitmentPost.role.ilike('%IGL%') | RecruitmentPost.role.ilike('%Leader%'))
        else:
            query = query.filter(RecruitmentPost.role.ilike(f'%{role}%'))
            
    posts = query.order_by(RecruitmentPost.created_at.desc()).all()
    return render_template('team_finder.html', posts=posts, games=GAMES)

@main.route('/create-recruitment-post', methods=['POST'])
@login_required
def create_recruitment_post():
    from flask import request
    
    post_type = request.form.get('post_type')
    game = request.form.get('game')
    role = request.form.get('role')
    description = request.form.get('description')
    
    if not post_type or not game:
        flash('Tipul și jocul sunt obligatorii!', 'danger')
        return redirect(url_for('main.team_finder'))
        
    post = RecruitmentPost(
        user_id=current_user.id,
        post_type=post_type,
        game=game,
        role=role,
        description=description
    )
    
    if post_type == 'LFP':
        team = Team.query.filter_by(owner_id=current_user.id).first()
        if team:
            post.team_id = team.id
        else:
            flash('Trebuie să fii proprietarul unei echipe pentru a căuta jucători!', 'warning')
            return redirect(url_for('main.team_finder'))
            
    db.session.add(post)
    if not _db_commit('postare anunt team finder'):
        flash('Eroare la postarea anunțului. Încearcă din nou.', 'danger')
        return redirect(url_for('main.team_finder'))

    flash('Anunțul a fost postat cu succes!', 'success')
    return redirect(url_for('main.team_finder'))

@main.route('/send-message/<int:recipient_id>', methods=['POST'])
@login_required
def send_message(recipient_id):
    from app.main.utils import create_notification
    from flask import request
    
    message_content = request.form.get('message')
    if not message_content:
        flash('Mesajul nu poate fi gol!', 'danger')
        return redirect(url_for('main.team_finder'))
        
    create_notification(
        recipient_id,
        f'Mesaj de la {current_user.username}',
        message_content,
        type='message',
        action_url=url_for('main.profile', username=current_user.username)
    )
    
    flash('Mesajul a fost trimis!', 'success')
    recipient = User.query.get(recipient_id)
    if recipient:
        return redirect(url_for('main.profile', username=recipient.username))
    return redirect(url_for('main.team_finder'))


@main.route('/apply-team/<int:team_id>', methods=['POST'])
@login_required
def apply_team(team_id):
    from app.models import Team, TeamMember, TeamInvite
    from app.main.utils import create_notification
    
    team = Team.query.get_or_404(team_id)
    
    # Verificăm dacă e deja în echipă
    if TeamMember.query.filter_by(team_id=team.id, user_id=current_user.id).first():
        flash('Ești deja în această echipă!', 'warning')
        return redirect(url_for('main.team_finder'))
        
    # Verificăm dacă există deja o cerere în așteptare
    existing_request = TeamInvite.query.filter_by(team_id=team.id, user_id=current_user.id, status='pending', type='request').first()
    if existing_request:
        flash('Ai trimis deja o cerere de înscriere pentru această echipă.', 'warning')
        return redirect(url_for('main.team_finder'))
        
    # Creăm cererea
    request_invite = TeamInvite(team_id=team.id, user_id=current_user.id, type='request')
    db.session.add(request_invite)
    if not _db_commit('aplicatie echipa'):
        flash('Eroare la trimiterea cererii. Încearcă din nou.', 'danger')
        return redirect(url_for('main.team_finder'))

    create_notification(
        team.owner_id,
        title=f'Aplicație Nouă: {current_user.username}',
        message=f'Utilizatorul {current_user.username} a aplicat pentru a se alătura echipei tale, {team.name}. Poți accepta din profilul echipei.',
        type='team',
        action_url=url_for('teams.detail', id=team.id)
    )
    
    flash('Cererea ta de înscriere a fost trimisă echipei cu succes!', 'success')
    return redirect(url_for('main.team_finder'))

def _get_match_eager():
    return (
        selectinload(Match.tournament),
        selectinload(Match.user1),
        selectinload(Match.user2),
        selectinload(Match.team1),
        selectinload(Match.team2),
    )

def _matches_context(game=None):
    """Build live/upcoming/finished lists for the matches page, optionally scoped to one game."""
    live_q = Match.query.options(*_get_match_eager()).filter_by(status='live')
    upcoming_q = Match.query.options(*_get_match_eager()).filter(Match.status.in_(['pending', 'bye']))
    finished_q = Match.query.options(*_get_match_eager()).filter_by(status='finished')

    if game:
        live_q = live_q.join(Tournament).filter(Tournament.game == game)
        upcoming_q = upcoming_q.join(Tournament).filter(Tournament.game == game)
        finished_q = finished_q.join(Tournament).filter(Tournament.game == game)

    return {
        'live_matches': live_q.order_by(Match.id.desc()).all(),
        'upcoming_matches': upcoming_q.order_by(Match.id.desc()).all(),
        # "Rezultate recente": newest finished first, capped so the page stays fast.
        'finished_matches': finished_q.order_by(Match.played_at.desc(), Match.id.desc()).limit(50).all(),
    }

@main.route('/meciuri')
def matches():
    return render_template('matches.html', current_game=None, **_matches_context())

@main.route('/meciuri/<game>')
def matches_game(game):
    if game not in GAMES:
        abort(404)
    return render_template('matches.html', current_game=game, game_info=GAMES[game],
                           **_matches_context(game))

@main.route('/meciuri/<game>/editor')
@login_required
def matches_editor(game):
    if game not in GAMES:
        abort(404)
    if not current_user.is_admin:
        abort(403)
    editable = (Match.query.options(*_get_match_eager())
                .join(Tournament)
                .filter(Tournament.game == game)
                .filter(Match.status.in_(['live', 'pending']))
                .order_by((Match.status != 'live'), Match.id.desc())
                .all())
    return render_template('matches_editor.html', game=game, game_info=GAMES[game], matches=editable)

@main.route('/meciuri/<game>/editor-br')
@login_required
def matches_editor_br(game):
    if game not in GAMES:
        abort(404)
    if not current_user.is_admin:
        abort(403)
    from app.models import BRMatch
    editable = (BRMatch.query
                .join(Tournament)
                .filter(Tournament.game == game)
                .filter(BRMatch.status.in_(['live', 'pending']))
                .order_by((BRMatch.status != 'live'), BRMatch.id.desc())
                .all())
    # Same placement points map the backend uses in tournaments.br_update_score.
    points_map = {1: 10, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2, 7: 1, 8: 1}
    return render_template('matches_editor_br.html', game=game, game_info=GAMES[game],
                           matches=editable, points_map=points_map)

@main.route('/jocuri')
def games():
    return render_template('games.html', games=GAMES)

@main.route('/jocuri/<game>')
def game_detail(game):
    if game not in GAMES:
        abort(404)
    game_info = GAMES[game]
    tournaments = Tournament.query.filter_by(game=game)\
                            .order_by(Tournament.created_at.desc()).all()
                            
    from app.models import Team
    teams = Team.query.filter_by(game=game).order_by(Team.elo_rating.desc()).all()
    
    return render_template('game_detail.html', game=game,
                           game_info=game_info, tournaments=tournaments, teams=teams)

from app import cache

@main.route('/clasament')
@cache.cached(timeout=300, query_string=True)
def leaderboard():
    game = request.args.get('game', '')
    
    from app.models import User, Team
    
    u_query = User.query
    if game:
        u_query = u_query.filter_by(favorite_game=game)
        
    top_users = u_query.order_by(User.elo_rating.desc(), User.wins.desc()).limit(10).all()
    
    users_with_stats = []
    for u in top_users:
        u_teams = [m.team for m in u.memberships if m.team]
        u_games = list(set([t.game for t in u_teams if t.game]))
        u.played_games = ','.join(u_games)
        users_with_stats.append({
            'user': u,
            'wins': u.wins or 0,
            'losses': u.losses or 0,
            'trophies': u.trophies_count or 0,
            'elo': u.elo_rating or 1000,
            'streak': u.current_win_streak or 0
        })
        
    t_query = Team.query
    if game:
        t_query = t_query.filter_by(game=game)
        
    top_teams = t_query.order_by(Team.elo_rating.desc(), Team.wins.desc()).limit(10).all()
    
    teams_with_stats = []
    for t in top_teams:
        teams_with_stats.append({
            'team': t,
            'wins': t.wins or 0,
            'losses': t.losses or 0,
            'trophies': t.trophies_count or 0,
            'elo': t.elo_rating or 1000,
            'streak': t.current_win_streak or 0
        })
        
    from app.models import Match
    recent_matches = Match.query.filter_by(status='finished').order_by(Match.played_at.desc()).limit(5).all()
    rivalry = Match.query.filter_by(status='pending').order_by(Match.created_at.desc()).first()
        
    return render_template('leaderboard.html', teams=teams_with_stats, users=users_with_stats, games=GAMES, selected_game=game, recent_matches=recent_matches, rivalry=rivalry)

@main.route('/leaderboard/teams')
@cache.cached(timeout=300, query_string=True)
def leaderboard_teams():
    """AJAX endpoint for team pagination - returns HTML fragments"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    from app.models import Team
    
    pagination = Team.query.order_by(Team.elo_rating.desc(), Team.wins.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    teams_with_stats = []
    for t in pagination.items:
        teams_with_stats.append({
            'team': t,
            'wins': t.wins or 0,
            'losses': t.losses or 0,
            'trophies': t.trophies_count or 0,
            'elo': t.elo_rating or 1000,
            'streak': t.current_win_streak or 0
        })
    
    start_idx = (page - 1) * per_page
    return render_template('leaderboard_teams_fragment.html', teams=teams_with_stats, start_idx=start_idx, games=GAMES)

@main.route('/leaderboard/users')
@cache.cached(timeout=300, query_string=True)
def leaderboard_users():
    """AJAX endpoint for user pagination - returns HTML fragments"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    from app.models import User
    
    pagination = User.query.order_by(User.elo_rating.desc(), User.wins.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    users_with_stats = []
    for u in pagination.items:
        u_teams = [m.team for m in u.memberships if m.team]
        u_games = list(set([t.game for t in u_teams if t.game]))
        u.played_games = ','.join(u_games)
        
        users_with_stats.append({
            'user': u,
            'wins': u.wins or 0,
            'losses': u.losses or 0,
            'trophies': u.trophies_count or 0,
            'elo': u.elo_rating or 1000,
            'streak': u.current_win_streak or 0
        })
    
    start_idx = (page - 1) * per_page
    return render_template('leaderboard_users_fragment.html', users=users_with_stats, start_idx=start_idx)

@main.route('/predictii')
@login_required
def predictions():
    from app.models import Match, MatchVote
    matches = Match.query.filter(Match.status.in_(['pending', 'live'])).all()
    user_votes = {v.match_id: v for v in MatchVote.query.filter_by(user_id=current_user.id).all()}
    return render_template('predictii.html', matches=matches, user_votes=user_votes)

@main.route('/predictii/istoric')
@login_required
def betting_history():
    from app.models import MatchVote
    votes = MatchVote.query.filter_by(user_id=current_user.id).order_by(MatchVote.created_at.desc()).all()
    return render_template('istoric_pariuri.html', votes=votes)

@main.route('/challenge/send/<int:user_id>', methods=['POST'])
@login_required
def send_challenge(user_id):
    from app.models import Challenge, User, Notification
    receiver = User.query.get_or_404(user_id)
    
    if receiver.id == current_user.id:
        flash('Nu te poți provoca singur!', 'danger')
        return redirect(url_for('main.profile', username=receiver.username))
        
    game = request.form.get('game', '').strip()
    message = request.form.get('message', '').strip()
    
    if not game:
        flash('Trebuie să alegi un joc pentru duel!', 'danger')
        return redirect(url_for('main.profile', username=receiver.username))
        
    # Check if a pending challenge already exists
    existing = Challenge.query.filter_by(sender_id=current_user.id, receiver_id=receiver.id, status='pending').first()
    if existing:
        flash('Ai trimis deja o provocare acestui jucător!', 'warning')
        return redirect(url_for('main.profile', username=receiver.username))
        
    challenge = Challenge(sender_id=current_user.id, receiver_id=receiver.id, game=game, message=message)
    notif = Notification(
        user_id=receiver.id,
        title='Provocare la Duel! ⚔️',
        message=f'{current_user.username} te-a provocat la un duel în {game.upper()}!',
        type='challenge'
    )
    db.session.add(challenge)
    db.session.add(notif)
    if not _db_commit('trimitere provocare duel'):
        flash('Eroare la trimiterea provocării. Încearcă din nou.', 'danger')
        return redirect(url_for('main.profile', username=receiver.username))

    # Grant Challenger achievement to sender
    from app.main.utils import grant_achievement
    grant_achievement(current_user.id, 'Challenger')

    flash(f'L-ai provocat pe {receiver.username} la duel!', 'success')
    return redirect(url_for('main.profile', username=receiver.username))

@main.route('/challenge/respond/<int:challenge_id>/<action>', methods=['POST'])
@login_required
def respond_challenge(challenge_id, action):
    import random
    from app.models import Challenge, Match, Tournament, Notification
    challenge = Challenge.query.get_or_404(challenge_id)
    
    if challenge.receiver_id != current_user.id:
        flash('Nu ai permisiunea de a răspunde la această provocare.', 'danger')
        return redirect(url_for('main.profile', username=current_user.username))
        
    if challenge.status != 'pending':
        flash('Această provocare a fost deja procesată.', 'info')
        return redirect(url_for('main.profile', username=current_user.username))
        
    if action == 'accept':
        challenge.status = 'accepted'
        
        # Grant Challenger achievement to receiver
        from app.main.utils import grant_achievement
        grant_achievement(current_user.id, 'Challenger')
        
        # Find or create a "Dueluri Amicale" tournament per game
        game_slug = challenge.game.lower().replace(' ', '_')[:20]
        t = Tournament.query.filter_by(name=f'Dueluri Amicale ({game_slug})', game=game_slug).first()
        if not t:
            # Use 'multi' only as fallback slug
            t = Tournament(name=f'Dueluri Amicale ({game_slug})', game=game_slug, type='solo',
                           status='ongoing', max_teams=9999, created_by=current_user.id,
                           format='single_elimination')
            db.session.add(t)
            if not _db_commit('creare turneu duel'):
                flash('Eroare la crearea meciului. Încearcă din nou.', 'danger')
                return redirect(url_for('main.profile', username=current_user.username))

        # Create the match
        match = Match(
            tournament_id=t.id,
            round=1,
            match_number=random.randint(1000, 9999),
            user1_id=challenge.sender_id,
            user2_id=challenge.receiver_id,
            status='live',
            score1=0,
            score2=0
        )
        db.session.add(match)
        
        # Notify sender
        notif = Notification(
            user_id=challenge.sender_id,
            title='Provocare Acceptată! ⚔️',
            message=f'{current_user.username} a acceptat duelul tău în {challenge.game.upper()}!',
            type='success'
        )
        db.session.add(notif)
        
        flash('Ai acceptat duelul! Meciul este acum LIVE.', 'success')
        
    elif action == 'reject':
        challenge.status = 'rejected'
        
        # Notify sender
        notif = Notification(
            user_id=challenge.sender_id,
            title='Provocare Respinsă',
            message=f'{current_user.username} a respins duelul tău.',
            type='info'
        )
        db.session.add(notif)
        
        flash('Ai respins duelul.', 'info')
        
    if not _db_commit('raspuns provocare duel'):
        flash('Eroare la procesarea răspunsului. Încearcă din nou.', 'danger')
        return redirect(url_for('main.profile', username=current_user.username))

    return redirect(url_for('main.profile', username=current_user.username))


# ──────────────────────────────────────────────────────────────────────
# Funcții helper pentru pagina de profil.
# Au fost extrase din profile() pentru lizibilitate. Fiecare e o bucată
# independentă de logică — comportamentul e identic cu cel original.
# ──────────────────────────────────────────────────────────────────────

def _get_profile_friends(user):
    """Întoarce lista de prieteni (status accepted) ai utilizatorului."""
    friendships = Friendship.query.filter(
        ((Friendship.user_id == user.id) | (Friendship.friend_id == user.id)) &
        (Friendship.status == 'accepted')
    ).all()
    friends = []
    for f in friendships:
        if f.user_id == user.id:
            friends.append(f.friend)
        else:
            friends.append(f.user)
    return friends


def _assign_online_statuses(user, friends):
    """Atribuie un status online (simulat, determinist per id) userului și prietenilor."""
    import random
    game_keys = list(GAMES.keys()) if GAMES else ['cs2', 'valorant', 'dota2']

    for f in friends:
        rng = random.Random(f.id)
        status_roll = rng.random()
        if status_roll < 0.4:
            f.online_status = 'online'
        elif status_roll < 0.7:
            f.online_status = 'in-game'
            f.online_status_game = rng.choice(game_keys)
        else:
            f.online_status = 'offline'

    if user.last_seen:
        diff = datetime.now(timezone.utc) - user.last_seen.replace(tzinfo=timezone.utc)
        if diff.total_seconds() < 300:
            user.online_status = 'online'
            return
    rng = random.Random(user.id)
    user.online_status = rng.choice(['online', 'in-game', 'offline'])
    if user.online_status == 'in-game':
        user.online_status_game = rng.choice(game_keys)


def _get_relationship_state(user, friends):
    """Determină starea relației dintre vizitator și profilul vizitat."""
    state = {
        'friend_requests_received': [],
        'team_invites': [],
        'is_friend': False,
        'has_sent_request': False,
        'has_received_request': False,
    }
    if not current_user.is_authenticated:
        return state

    if current_user.id == user.id:
        state['friend_requests_received'] = Friendship.query.filter_by(
            friend_id=user.id, status='pending').all()
        state['team_invites'] = TeamInvite.query.filter_by(
            user_id=user.id, status='pending').all()
    else:
        if current_user in friends:
            state['is_friend'] = True
        elif Friendship.query.filter_by(user_id=current_user.id, friend_id=user.id, status='pending').first():
            state['has_sent_request'] = True
        elif Friendship.query.filter_by(user_id=user.id, friend_id=current_user.id, status='pending').first():
            state['has_received_request'] = True
    return state


def _compute_dynamic_record(all_finished, user, team_ids):
    """Calculează wins/losses reale din meciurile finalizate."""
    dynamic_wins = 0
    dynamic_losses = 0
    for m in all_finished:
        if m.tournament and m.tournament.type == 'solo':
            if m.winner_user_id == user.id:
                dynamic_wins += 1
            elif m.winner_user_id is not None:
                dynamic_losses += 1
        else:
            if m.winner_id in team_ids:
                dynamic_wins += 1
            elif m.winner_id is not None:
                dynamic_losses += 1
    return dynamic_wins, dynamic_losses


def _compute_streak(finished_matches, user, team_ids):
    """Întoarce (match_results, current_streak, streak_type) pentru ultimele 10 meciuri."""
    match_results = []
    for m in finished_matches[:10]:
        if m.winner_user_id == user.id:
            match_results.append('W')
        elif m.tournament.type != 'solo' and m.winner_id in team_ids:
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
    return match_results, current_streak, streak_type


def _compute_rival(finished_matches, user):
    """Găsește adversarul cel mai jucat (doar meciuri solo)."""
    opponent_count = {}
    for m in finished_matches:
        if m.tournament.type == 'solo':
            opp_id = m.user2_id if m.user1_id == user.id else m.user1_id
            if opp_id:
                if opp_id not in opponent_count:
                    opponent_count[opp_id] = {'wins': 0, 'losses': 0}
                if m.winner_user_id == user.id:
                    opponent_count[opp_id]['wins'] += 1
                else:
                    opponent_count[opp_id]['losses'] += 1

    if not opponent_count:
        return None
    rival_id = max(opponent_count, key=lambda k: opponent_count[k]['wins'] + opponent_count[k]['losses'])
    rival_user = User.query.get(rival_id)
    if not rival_user:
        return None
    return {
        'user': rival_user,
        'wins': opponent_count[rival_id]['wins'],
        'losses': opponent_count[rival_id]['losses'],
    }


def _build_activity_heatmap(user, matches_query):
    """Construiește heatmap-ul de activitate (stil GitHub) pe ultimele 18 săptămâni."""
    import datetime as dt_mod
    from app.models import Activity

    today = dt_mod.date.today()
    current_week_sunday = today - dt_mod.timedelta(days=(today.weekday() + 1) % 7)
    start_date = current_week_sunday - dt_mod.timedelta(weeks=17)
    start_datetime = dt_mod.datetime.combine(start_date, dt_mod.time.min)

    activity_by_day = {}

    db_activities = user.activities.filter(Activity.created_at >= start_datetime).all()
    for act in db_activities:
        if act.created_at:
            d = act.created_at.date()
            activity_by_day[d] = activity_by_day.get(d, 0) + 1

    recent_matches = matches_query.filter(
        Match.status == 'finished',
        Match.played_at >= start_datetime
    ).all()
    for m in recent_matches:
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
            'date_pretty': current_date.strftime('%d %b %Y'),
            'count': count,
            'level': level
        })
        current_date += dt_mod.timedelta(days=1)
    return heatmap_days


@main.route('/profil/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    teams = [m.team for m in user.memberships.all()]

    # ── Prieteni + status online ────────────────────────────────────────
    friends = _get_profile_friends(user)
    _assign_online_statuses(user, friends)

    # ── Starea relației cu vizitatorul ──────────────────────────────────
    rel = _get_relationship_state(user, friends)
    friend_requests_received = rel['friend_requests_received']
    team_invites = rel['team_invites']
    is_friend = rel['is_friend']
    has_sent_request = rel['has_sent_request']
    has_received_request = rel['has_received_request']

    # ── Meciuri (cu paginare) ───────────────────────────────────────────
    user_team_ids = [t.id for t in teams if t]
    matches_query = Match.query.options(selectinload(Match.tournament)).filter(
        (Match.user1_id == user.id) |
        (Match.user2_id == user.id) |
        (Match.team1_id.in_(user_team_ids)) |
        (Match.team2_id.in_(user_team_ids))
    ).order_by(Match.id.desc())

    try:
        matches_page = int(request.args.get('matches_page', 1))
    except (ValueError, TypeError):
        matches_page = 1
    per_page = 10
    total_matches = matches_query.count()
    user_matches = matches_query.offset((matches_page - 1) * per_page).limit(per_page).all()
    has_more_matches = (matches_page * per_page) < total_matches
    user_tournaments = [p.tournament for p in user.tournaments_participated]

    team_ids = [t.id for t in teams]

    # ── Win/Loss dinamic (sursă de adevăr: meciurile finalizate) ────────
    all_finished = matches_query.filter(Match.status == 'finished').all()
    wins, losses = _compute_dynamic_record(all_finished, user, team_ids)

    if user.wins != wins or user.losses != losses:
        user.wins = wins
        user.losses = losses
        _db_commit('sync wins/losses profil')

    # ── Turnee câștigate (proprii + ale echipelor) ──────────────────────
    won_tournaments = []
    for t in user.tournaments_won:
        won_tournaments.append(t)
    for team in teams:
        for t in team.tournaments_won:
            if t not in won_tournaments:
                won_tournaments.append(t)

    # ── Streak (ultimele 10 meciuri afișate) ────────────────────────────
    finished_matches = [m for m in user_matches if m.status == 'finished']
    match_results, current_streak, streak_type = _compute_streak(finished_matches, user, team_ids)

    # ── Rating stil FIFA (cap 99, minim 40) ─────────────────────────────
    total_matches = wins + losses
    win_pct = (wins / total_matches * 100) if total_matches > 0 else 0
    trophies = len(won_tournaments)
    rating = min(99, int((win_pct * 0.4) + (trophies * 10) + (user.level * 3) + (total_matches * 0.5)))
    rating = max(rating, 40)

    # ── Progres XP ──────────────────────────────────────────────────────
    xp_for_next = user.level * 500
    xp_current = user.xp
    xp_pct = min(100, int((xp_current / xp_for_next) * 100)) if xp_for_next > 0 else 0

    # ── Rival, achievements, activități, heatmap ────────────────────────
    from app.models import UserAchievement, Achievement, Activity
    rival = _compute_rival(finished_matches, user)
    user_achievements = UserAchievement.query.filter_by(user_id=user.id).all()
    all_achievements = Achievement.query.all()
    user_activities = user.activities.order_by(Activity.created_at.desc()).limit(20).all()
    heatmap_days = _build_activity_heatmap(user, matches_query)

    # ── Inventar shop (doar pe profilul propriu) ────────────────────────
    purchased_items = []
    if current_user.is_authenticated and current_user.id == user.id:
        try:
            purchased_items = json.loads(user.purchased_items or '[]')
        except (json.JSONDecodeError, TypeError, ValueError):
            pass

    return render_template('profile.html', profile_user=user, teams=teams,
                           friends=friends, friend_requests_received=friend_requests_received,
                           is_friend=is_friend, has_sent_request=has_sent_request,
                           has_received_request=has_received_request, team_invites=team_invites,
                           countries=COUNTRIES, games=GAMES, user_matches=user_matches, user_tournaments=user_tournaments,
                           wins=wins, losses=losses, won_tournaments=won_tournaments,
                           match_results=match_results, current_streak=current_streak, streak_type=streak_type,
                           rating=rating, xp_current=xp_current, xp_for_next=xp_for_next, xp_pct=xp_pct,
                           rival=rival, user_achievements=user_achievements, all_achievements=all_achievements,
                           trophies=trophies, user_activities=user_activities, heatmap_days=heatmap_days,
                           matches_page=matches_page, has_more_matches=has_more_matches,
                           shop_items=SHOP_ITEMS, shop_categories=SHOP_CATEGORIES, purchased_items=purchased_items)



@main.route('/profil/<username>/matches_fragment')
def profile_matches_fragment(username):
    # Returns HTML fragment for next page of matches (used by Load More)
    user = User.query.filter_by(username=username).first_or_404()
    teams = [m.team for m in user.memberships.all()]
    user_team_ids = [t.id for t in teams if t]

    matches_query = Match.query.options(selectinload(Match.tournament)).filter(
        (Match.user1_id == user.id) | 
        (Match.user2_id == user.id) | 
        (Match.team1_id.in_(user_team_ids)) | 
        (Match.team2_id.in_(user_team_ids))
    ).order_by(Match.id.desc())

    try:
        page = int(request.args.get('page', 1))
    except Exception:
        page = 1
    per_page = 10
    matches = matches_query.offset((page-1)*per_page).limit(per_page).all()

    return render_template('profile_matches_fragment.html', user_matches=matches, teams=teams, profile_user=user)

@main.route('/editeaza-profil', methods=['GET', 'POST'])
@login_required
def edit_profile():
    user = current_user
    if request.method == 'POST':
        user.first_name = request.form.get('first_name', '').strip()
        user.last_name = request.form.get('last_name', '').strip()
        user.bio = request.form.get('bio', '').strip()
        
        games = request.form.getlist('favorite_game')
        user.favorite_game = ','.join([g.strip() for g in games if g.strip()])
        
        user.country = request.form.get('country', 'MD').strip()
        
        consoles = request.form.getlist('console')
        user.console = ','.join([c.strip() for c in consoles if c.strip()])
        
        user.social_telegram = request.form.get('telegram', '').strip()
        user.social_whatsapp = request.form.get('whatsapp', '').strip()
        user.social_youtube = request.form.get('youtube', '').strip()
        user.social_tiktok = request.form.get('tiktok', '').strip()
        user.social_instagram = request.form.get('instagram', '').strip()
        user.social_facebook = request.form.get('facebook', '').strip()
        user.social_discord = request.form.get('discord', '').strip()
        user.social_steam = request.form.get('steam', '').strip()
        
        avatar = request.files.get('avatar')
        if avatar and avatar.filename:
            avatar_fn = save_avatar(avatar)
            user.avatar_file = avatar_fn
            
        banner = request.files.get('banner')
        if banner and banner.filename:
            banner_fn = save_banner(banner)
            user.banner_file = banner_fn

        if not _db_commit('editare profil'):
            flash('Eroare la salvarea profilului. Încearcă din nou.', 'danger')
            return render_template('edit_profile.html', games=GAMES, countries=COUNTRIES, user=user)
        flash('Profilul tău a fost actualizat!', 'success')
        return redirect(url_for('main.profile', username=user.username))

    return render_template('edit_profile.html', games=GAMES, countries=COUNTRIES, user=user)

@main.route('/profil/<int:user_id>/editeaza', methods=['GET', 'POST'])
@login_required
def admin_edit_profile(user_id):
    if not current_user.is_admin:
        abort(403)
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.first_name = request.form.get('first_name', '').strip()
        user.last_name = request.form.get('last_name', '').strip()
        user.bio = request.form.get('bio', '').strip()
        
        games = request.form.getlist('favorite_game')
        user.favorite_game = ','.join([g.strip() for g in games if g.strip()])
        
        user.country = request.form.get('country', 'MD').strip()
        
        consoles = request.form.getlist('console')
        user.console = ','.join([c.strip() for c in consoles if c.strip()])
        
        user.social_telegram = request.form.get('telegram', '').strip()
        user.social_whatsapp = request.form.get('whatsapp', '').strip()
        user.social_youtube = request.form.get('youtube', '').strip()
        user.social_tiktok = request.form.get('tiktok', '').strip()
        user.social_instagram = request.form.get('instagram', '').strip()
        user.social_facebook = request.form.get('facebook', '').strip()
        user.social_discord = request.form.get('discord', '').strip()
        user.social_steam = request.form.get('steam', '').strip()
        
        avatar = request.files.get('avatar')
        if avatar and avatar.filename:
            avatar_fn = save_avatar(avatar)
            user.avatar_file = avatar_fn
            
        banner = request.files.get('banner')
        if banner and banner.filename:
            banner_fn = save_banner(banner)
            user.banner_file = banner_fn
        if not _db_commit('admin editare profil'):
            flash('Eroare la salvarea profilului. Încearcă din nou.', 'danger')
            return render_template('edit_profile.html', games=GAMES, countries=COUNTRIES, user=user)
        flash(f'Profilul lui {user.username} a fost actualizat!', 'success')
        return redirect(url_for('main.profile', username=user.username))

    return render_template('edit_profile.html', games=GAMES, countries=COUNTRIES, user=user)

@main.route('/adauga-prieten/<int:user_id>', methods=['POST'])
@login_required
def add_friend(user_id):
    user_to_add = User.query.get_or_404(user_id)
    if user_to_add.id == current_user.id:
        flash('Nu te poți adăuga pe tine însuți!', 'danger')
        return redirect(url_for('main.profile', username=user_to_add.username))
        
    existing = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) & (Friendship.friend_id == user_to_add.id)) |
        ((Friendship.user_id == user_to_add.id) & (Friendship.friend_id == current_user.id))
    ).first()
    
    if existing:
        flash('Există deja o cerere sau o prietenie!', 'warning')
        return redirect(url_for('main.profile', username=user_to_add.username))
        
    friendship = Friendship(user_id=current_user.id, friend_id=user_to_add.id)
    notif = Notification(
        user_id=user_to_add.id,
        title='Cerere de prietenie',
        message=f'{current_user.username} vrea să fie prieten cu tine.',
        type='info'
    )
    db.session.add(friendship)
    db.session.add(notif)
    if not _db_commit('cerere prietenie'):
        flash('Eroare la trimiterea cererii. Încearcă din nou.', 'danger')
        return redirect(url_for('main.profile', username=user_to_add.username))

    flash(f'Cererea de prietenie a fost trimisă către {user_to_add.username}!', 'success')
    return redirect(url_for('main.profile', username=user_to_add.username))

@main.route('/prietenie/<int:request_id>/<action>', methods=['POST'])
@login_required
def respond_friend_request(request_id, action):
    req = Friendship.query.get_or_404(request_id)
    
    if req.friend_id != current_user.id:
        flash('Nu ai permisiunea de a răspunde la această cerere.', 'danger')
        return redirect(url_for('main.profile', username=current_user.username))
        
    if action == 'accept':
        req.status = 'accepted'
        
        # Create notification for requester
        notif = Notification(
            user_id=req.user_id,
            title='Cerere de prietenie acceptată',
            message=f'{current_user.username} a acceptat cererea ta de prietenie.',
            type='success'
        )
        db.session.add(notif)
        
        flash(f'Ai acceptat cererea de la {req.user.username}!', 'success')
    elif action == 'reject':
        db.session.delete(req)
        flash('Cererea a fost ștearsă.', 'info')
        
    if not _db_commit('raspuns cerere prietenie'):
        flash('Eroare la procesarea cererii. Încearcă din nou.', 'danger')
        return redirect(url_for('main.profile', username=current_user.username))

    if action == 'accept':
        # Check friends count for both current_user and req.user_id
        def check_friend_achievement(uid):
            from app.models import Friendship
            from app.main.utils import grant_achievement
            count = Friendship.query.filter(
                ((Friendship.user_id == uid) | (Friendship.friend_id == uid)) & 
                (Friendship.status == 'accepted')
            ).count()
            if count >= 3:
                grant_achievement(uid, 'Prietenos')
                
        check_friend_achievement(current_user.id)
        check_friend_achievement(req.user_id)
        
    return redirect(url_for('main.profile', username=current_user.username))

from flask import jsonify
from app.models import Notification

@main.route('/notificari')
@login_required
def notifications():
    selected_type = request.args.get('type', 'all')
    query = Notification.query.filter_by(user_id=current_user.id)
    if selected_type != 'all':
        query = query.filter_by(type=selected_type)

    notifs = query.order_by(Notification.created_at.desc()).limit(50).all()
    unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    type_counts = {
        'all': Notification.query.filter_by(user_id=current_user.id).count(),
        'message': Notification.query.filter_by(user_id=current_user.id, type='message').count(),
        'team': Notification.query.filter_by(user_id=current_user.id, type='team').count(),
        'challenge': Notification.query.filter_by(user_id=current_user.id, type='challenge').count(),
        'success': Notification.query.filter_by(user_id=current_user.id, type='success').count(),
        'achievement': Notification.query.filter_by(user_id=current_user.id, type='achievement').count(),
    }
    
    # Fetch pending requests and invites
    from app.models import Friendship, TeamInvite
    friend_requests_received = Friendship.query.filter_by(friend_id=current_user.id, status='pending').all()
    team_invites = TeamInvite.query.filter_by(user_id=current_user.id, status='pending').all()
    
    return render_template(
        'notifications.html',
        notifications=notifs,
        selected_type=selected_type,
        type_counts=type_counts,
        unread_count=unread_count,
        friend_requests_received=friend_requests_received,
        team_invites=team_invites
    )

@main.route('/notificari/citit/<int:notif_id>', methods=['POST'])
@login_required
def mark_notif_read(notif_id):
    notif = Notification.query.get_or_404(notif_id)
    if notif.user_id != current_user.id:
        abort(403)
    notif.is_read = True
    if not _db_commit('marcare notificare citita'):
        flash('Eroare la actualizare. Încearcă din nou.', 'danger')
    return redirect(url_for('main.notifications'))

@main.route('/notificari/marcheaza-tot-citit', methods=['POST'])
@login_required
def mark_all_notifs_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({Notification.is_read: True})
    _db_commit('marcare toate notificarile citite')
    return redirect(url_for('main.notifications'))

@main.route('/api/notificari/necitite')
@login_required
def get_unread_notifications():
    notifs = Notification.query.filter_by(user_id=current_user.id, is_read=False).order_by(Notification.created_at.desc()).all()
    return jsonify([{
        'id': n.id,
        'title': n.title,
        'message': n.message,
        'type': n.type,
        'action_url': n.action_url,
        'created_at': n.created_at.strftime('%H:%M')
    } for n in notifs])

@main.route('/api/notificari/marcheaza-tot-citit', methods=['POST'])
@login_required
def api_mark_all_notifs_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({Notification.is_read: True})
    if not _db_commit('api marcare notificari citite'):
        return jsonify({'status': 'error', 'message': 'Eroare la salvare'}), 500
    return jsonify({'status': 'success'})

@main.route('/api/challenges/pending')
@login_required
def get_pending_challenges():
    from app.models import Challenge
    challenges = Challenge.query.filter_by(receiver_id=current_user.id, status='pending').all()
    return jsonify([{
        'id': c.id,
        'sender': c.sender.username,
        'game': c.game,
        'message': c.message,
        'created_at': c.created_at.strftime('%H:%M')
    } for c in challenges])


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

@main.route('/OneSignalSDKWorker.js')
def onesignal_worker():
    from flask import send_from_directory
    return send_from_directory('static', 'js/OneSignalSDKWorker.js')

@main.app_template_filter('chat_render')
def chat_render(message):
    """Randează mesajele de chat: escape (XSS-safe) + [sticker:cod] -> emoji mare."""
    from markupsafe import Markup, escape
    import re
    from app.chat_assets import STICKER_MAP
    safe = str(escape(message or ''))

    def repl(m):
        emoji = STICKER_MAP.get(m.group(1), '❓')
        return f'<span class="chat-sticker">{emoji}</span>'

    return Markup(re.sub(r'\[sticker:([a-z0-9_]+)\]', repl, safe))


@main.route('/mesaje')
@login_required
def messages():
    from app.models import DirectMessage, User
    from sqlalchemy import or_, and_
    
    # Get all messages involving current user
    messages = DirectMessage.query.filter(
        or_(DirectMessage.sender_id == current_user.id,
            DirectMessage.receiver_id == current_user.id)
    ).order_by(DirectMessage.created_at.desc()).all()
    
    # Group by conversation partner
    conversations = {}
    for msg in messages:
        partner_id = msg.receiver_id if msg.sender_id == current_user.id else msg.sender_id
        if partner_id not in conversations:
            conversations[partner_id] = {
                'user': User.query.get(partner_id),
                'last_message': msg,
                'unread': 0
            }
        if msg.receiver_id == current_user.id and not msg.is_read:
            conversations[partner_id]['unread'] += 1
            
    # Open specific chat if requested
    active_user = request.args.get('user')
    chat_messages = []
    chat_partner = None
    
    if active_user:
        chat_partner = User.query.filter_by(username=active_user).first_or_404()
        chat_messages = DirectMessage.query.filter(
            or_(
                and_(DirectMessage.sender_id == current_user.id, DirectMessage.receiver_id == chat_partner.id),
                and_(DirectMessage.sender_id == chat_partner.id, DirectMessage.receiver_id == current_user.id)
            )
        ).order_by(DirectMessage.created_at.asc()).all()
        
        # Mark as read
        for msg in chat_messages:
            if msg.receiver_id == current_user.id and not msg.is_read:
                msg.is_read = True
        _db_commit('marcare mesaje citite')
        
    # Emoji & stickere deținute (pentru picker-ul de chat)
    import json as _json
    from app.chat_assets import get_user_chat_assets
    try:
        _purchased = _json.loads(current_user.purchased_items or '[]')
    except (ValueError, TypeError):
        _purchased = []
    _assets = get_user_chat_assets(_purchased)

    return render_template('messages.html',
                           conversations=conversations.values(),
                           chat_messages=chat_messages,
                           chat_partner=chat_partner,
                           chat_emojis=_assets['emojis'],
                           chat_stickers=_assets['stickers'])

@main.route('/mesaje/trimite', methods=['POST'])
@login_required
def send_direct_message():
    from app.models import DirectMessage, User
    
    receiver_username = request.form.get('receiver')
    message_text = request.form.get('message', '').strip()
    
    if not receiver_username or not message_text:
        flash('Eroare: Mesajul nu poate fi gol.', 'danger')
        return redirect(url_for('main.messages'))
        
    receiver = User.query.filter_by(username=receiver_username).first_or_404()
    
    msg = DirectMessage(
        sender_id=current_user.id,
        receiver_id=receiver.id,
        message=message_text
    )
    db.session.add(msg)
    if not _db_commit('trimitere mesaj direct'):
        flash('Eroare la trimiterea mesajului. Încearcă din nou.', 'danger')
        return redirect(url_for('main.messages'))

    return redirect(url_for('main.messages', user=receiver.username))


@main.route('/contacte', methods=['GET', 'POST'])
def contacte():
    from app.models import User, Tournament, Match, Team
    total_users = User.query.count()
    total_tournaments = Tournament.query.count()
    total_matches = Match.query.count()
    total_teams = Team.query.count()

    if request.method == 'POST':
        flash('Mesajul a fost trimis cu succes! Te vom contacta în scurt timp.', 'success')
        return redirect(url_for('main.contacte'))
    return render_template('contacte.html',
                           total_users=total_users,
                           total_tournaments=total_tournaments,
                           total_matches=total_matches,
                           total_teams=total_teams)
