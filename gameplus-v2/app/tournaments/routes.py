from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.tournaments import tournaments
from app.models import Tournament, TournamentParticipant, Team, Match, TournamentChatMessage
from app import db
from datetime import datetime, timezone
from app.tournaments.utils import save_tournament_file
from app.permissions import can_manage_tournament
import logging

logger = logging.getLogger(__name__)


def _br_commit(context='operațiune'):
    """Commit cu try/except + rollback + logging. Returnează True/False."""
    try:
        db.session.commit()
        return True
    except Exception as exc:
        db.session.rollback()
        logger.error('DB commit eșuat [%s]: %s', context, exc, exc_info=True)
        return False


def _resolve_match_bets(m, win_id):
    """
    Rezolvă pariurile GP pe un meci finalizat: plătește câștigătorii (2x miza),
    notifică toți pariorii, marchează voturile ca rezolvate.
    Extras din _do_update_score pentru lizibilitate.
    """
    from app.models import MatchVote
    from app.main.utils import create_notification

    winning_vote_for = None
    if m.tournament.type == 'solo':
        if win_id == m.user1_id:
            winning_vote_for = 1
        elif win_id == m.user2_id:
            winning_vote_for = 2
    else:
        if m.team1_id and win_id == m.team1_id:
            winning_vote_for = 1
        elif m.team2_id and win_id == m.team2_id:
            winning_vote_for = 2

    if not winning_vote_for:
        return

    unresolved_votes = MatchVote.query.filter_by(match_id=m.id, is_resolved=False).all()
    for v in unresolved_votes:
        if v.bet_amount > 0:
            if v.vote_for == winning_vote_for:
                winnings = v.bet_amount * 2
                v.user.coins = (v.user.coins or 0) + winnings
                create_notification(
                    v.user_id, title='🏆 Pariu Câștigător!',
                    message=f'Felicitări! Ai câștigat {winnings} GP pariind corect pe acest meci.',
                    type='system', action_url=url_for('tournaments.match_detail', mid=m.id),
                    commit=False)
            else:
                create_notification(
                    v.user_id, title='💔 Pariu Pierdut',
                    message=f'Din păcate, ai pierdut {v.bet_amount} GP pe acest meci.',
                    type='system', action_url=url_for('tournaments.match_detail', mid=m.id),
                    commit=False)
        v.is_resolved = True

@tournaments.route('/')
def list_tournaments():
    game   = request.args.get('game', '')
    status = request.args.get('status', '')
    q = Tournament.query
    if game:   q = q.filter_by(game=game)
    if status: q = q.filter_by(status=status)
    page = request.args.get('page', 1, type=int)
    pagination = q.order_by(Tournament.created_at.desc()).paginate(page=page, per_page=6, error_out=False)
    all_tournaments = pagination.items
    return render_template('tournaments/list.html', tournaments=all_tournaments,
                           pagination=pagination,
                           selected_game=game, selected_status=status)

@tournaments.route('/<int:tid>')
def detail(tid):
    t = Tournament.query.get_or_404(tid)
    participants = t.participants.all()
    matches = t.matches.order_by(Match.round, Match.match_number).all()
    # Group matches by round
    rounds = {}
    for m in matches:
        rounds.setdefault(m.round, []).append(m)
    # Verificăm dacă echipa utilizatorului este deja înscrisă, și colectăm echipele eligibile pentru a se înscrie
    user_team = None
    eligible_teams = []
    is_user_registered_solo = False
    
    if current_user.is_authenticated:
        if t.type == 'solo':
            if TournamentParticipant.query.filter_by(tournament_id=tid, user_id=current_user.id).first():
                is_user_registered_solo = True
        else:
            user_teams = [mem.team for mem in current_user.memberships.all() if mem.role in ['leader', 'captain']]
            for team in user_teams:
                if TournamentParticipant.query.filter_by(tournament_id=tid, team_id=team.id).first():
                    user_team = team
                elif team.game == t.game:
                    eligible_teams.append(team)
                    
    chat_messages = TournamentChatMessage.query.filter_by(tournament_id=tid).order_by(TournamentChatMessage.created_at.asc()).all()
    standings = t.get_group_standings()
    br_standings = t.get_br_standings() if t.format == 'battle_royale' else None
                
    return render_template('tournaments/detail.html', tournament=t,
                           participants=participants, rounds=rounds,
                           user_team=user_team, eligible_teams=eligible_teams,
                           is_user_registered_solo=is_user_registered_solo,
                           chat_messages=chat_messages,
                           standings=standings,
                           br_standings=br_standings)

@tournaments.route('/<int:tid>/bracket')
def bracket(tid):
    t = Tournament.query.get_or_404(tid)
    user_team = None
    if current_user.is_authenticated:
        user_teams = [mem.team for mem in current_user.memberships.all()]
        for team in user_teams:
            if TournamentParticipant.query.filter_by(
                    tournament_id=tid, team_id=team.id).first():
                user_team = team
                break
                
    if t.format == 'battle_royale':
        from app.models import BRMatch
        br_matches = t.br_matches.order_by(BRMatch.match_number).all()
        leaderboard = {}
        for m in br_matches:
            for score in m.scores:
                team = score.team
                if not team:
                    continue
                if team.id not in leaderboard:
                    leaderboard[team.id] = {
                        'team': team,
                        'wwcd': 0,
                        'kills': 0,
                        'placement_pts': 0,
                        'total_pts': 0
                    }
                lb = leaderboard[team.id]
                if score.placement == 1:
                    lb['wwcd'] += 1
                lb['kills'] += (score.kills or 0)
                lb['placement_pts'] += (score.placement_points or 0)
                lb['total_pts'] += (score.total_points or 0)
                
        # Sortare conform regulii PUBG oficiale:
        # total puncte → număr WWCD → kills (departajări în această ordine)
        sorted_leaderboard = sorted(leaderboard.values(), key=lambda x: (x['total_pts'], x['wwcd'], x['kills']), reverse=True)
        return render_template('tournaments/br_bracket.html', tournament=t, br_matches=br_matches, leaderboard=sorted_leaderboard, user_team=user_team)

    matches = t.matches.order_by(Match.round, Match.match_number).all()
    rounds = {}
    for m in matches:
        rounds.setdefault(m.round, []).append(m)
    return render_template('tournaments/bracket.html', tournament=t,
                           rounds=rounds, user_team=user_team)

@tournaments.route('/creare', methods=['GET'])
@login_required
def create():
    if not current_user.can_create_tournament:
        abort(403)
    return render_template('tournaments/select_game.html')

@tournaments.route('/creare/<game>', methods=['GET', 'POST'])
@login_required
def create_game(game):
    if not current_user.can_create_tournament:
        abort(403)
    if request.method == 'POST':
        name        = request.form.get('name', '').strip()
        t_type      = request.form.get('type', 'team')
        location_type = request.form.get('location_type', 'online')
        max_teams   = int(request.form.get('max_teams', 8))
        prize_pool  = request.form.get('prize_pool', '').strip()
        currency    = request.form.get('currency', 'MDL')
        VALID_CURRENCIES = {'MDL', 'EUR', 'USD', 'RON'}
        if currency not in VALID_CURRENCIES:
            currency = 'MDL'
        if not prize_pool:
            prize_pool = 'Fara premiu'
        description = request.form.get('description', '')
        rules       = request.form.get('rules', '')
        start_str   = request.form.get('start_date', '')
        start_date  = None
        if start_str:
            for fmt in ('%Y-%m-%dT%H:%M', '%Y-%m-%d'):
                try:
                    start_date = datetime.strptime(start_str, fmt)
                    break
                except ValueError:
                    pass
            if not start_date:
                flash('Formatul datei este invalid. Foloseste selectorul de data.', 'danger')
                return redirect(url_for('tournaments.create_game', game=game))

        format_type = request.form.get('format', 'single_elimination')
        if game in ('pubg', 'pubg_mobile'):
            format_type = 'battle_royale'
        platform    = request.form.get('platform', 'PC')
        if game == 'pubg_mobile':
            platform = 'mobile'
        region      = request.form.get('region', 'Europa')
        map_list = request.form.getlist('map_pool')
        if map_list and len(map_list) > 0 and map_list[0] != '':
            map_pool = ', '.join(map_list)
        else:
            map_pool = request.form.get('map_pool', '')
        perspective = request.form.get('perspective', 'FPP')
        badge_name  = request.form.get('badge_name', '')
        sponsor1_title = request.form.get('sponsor1_title', 'Prezentat de')
        sponsor2_title = request.form.get('sponsor2_title', 'Partener')
        sponsor1_link = request.form.get('sponsor1_link', '').strip()
        sponsor2_link = request.form.get('sponsor2_link', '').strip()
        header_sponsor1_title = request.form.get('header_sponsor1_title', 'Prezentat de')
        header_sponsor2_title = request.form.get('header_sponsor2_title', 'Partener')
        header_sponsor1_link = request.form.get('header_sponsor1_link', '').strip()
        header_sponsor2_link = request.form.get('header_sponsor2_link', '').strip()
        best_of     = int(request.form.get('best_of', 1))

        t = Tournament(name=name, game=game, type=t_type, location_type=location_type, format=format_type, max_teams=max_teams,
                       best_of=best_of,
                       prize_pool=prize_pool, currency=currency, description=description,
                       rules=rules, start_date=start_date,
                       region=region, platform=platform,
                       map_pool=map_pool, perspective=perspective, badge_name=badge_name,
                       sponsor1_title=sponsor1_title, sponsor2_title=sponsor2_title,
                       sponsor1_link=sponsor1_link, sponsor2_link=sponsor2_link,
                       header_sponsor1_title=header_sponsor1_title, header_sponsor2_title=header_sponsor2_title,
                       header_sponsor1_link=header_sponsor1_link, header_sponsor2_link=header_sponsor2_link,
                       created_by=current_user.id)
                       
        logo = request.files.get('logo')
        if logo and logo.filename:
            logo_fn = save_tournament_file(logo, folder='logos', size=(200, 200))
            t.logo_file = logo_fn
            
        bg = request.files.get('background')
        if bg and bg.filename:
            bg_fn = save_tournament_file(bg, folder='bgs', size=(1200, 400))
            t.bg_file = bg_fn

        sp1 = request.files.get('sponsor1')
        if sp1 and sp1.filename:
            sp1_fn = save_tournament_file(sp1, folder='sponsors', size=(400, 200))
            t.sponsor1_file = sp1_fn
            
        sp2 = request.files.get('sponsor2')
        if sp2 and sp2.filename:
            sp2_fn = save_tournament_file(sp2, folder='sponsors', size=(400, 200))
            t.sponsor2_file = sp2_fn
            
        hsp1 = request.files.get('header_sponsor1')
        if hsp1 and hsp1.filename:
            hsp1_fn = save_tournament_file(hsp1, folder='sponsors', size=(400, 200))
            t.header_sponsor1_file = hsp1_fn
            
        hsp2 = request.files.get('header_sponsor2')
        if hsp2 and hsp2.filename:
            hsp2_fn = save_tournament_file(hsp2, folder='sponsors', size=(400, 200))
            t.header_sponsor2_file = hsp2_fn

        db.session.add(t)
        if not _br_commit('creare turneu'):
            flash('Eroare la crearea turneului. Încearcă din nou.', 'danger')
            return redirect(url_for('tournaments.select_game'))
        
        from app.main.utils import log_activity
        log_activity(current_user.id, 'tournament_create', f'Un turneu nou de <span style="font-weight: 700; color: white;">{t.game.upper()}</span>: <span style="color: var(--orange); font-weight: 700;">{t.name}</span> a fost creat!', '🏆')
        
        flash(f'Turneul "{name}" a fost creat!', 'success')
        
        from app.main.utils import send_discord_webhook
        send_discord_webhook(f"🏆 **Turneu Nou Creat!**\nNume: {t.name}\nJoc: {t.game.upper()}\nPremiu: {t.prize_pool} {t.currency or 'MDL'}\nDetalii: {url_for('tournaments.detail', tid=t.id, _external=True)}")
        
        return redirect(url_for('tournaments.detail', tid=t.id))
        
    import os
    from flask import current_app
    template_path = os.path.join(current_app.root_path, 'templates', 'tournaments', 'forms', f'{game}.html')
    if os.path.exists(template_path):
        return render_template(f'tournaments/forms/{game}.html', game=game)
    return render_template('tournaments/forms/generic.html', game=game)

@tournaments.route('/<int:tid>/editeaza', methods=['GET', 'POST'])
@login_required
def edit(tid):
    t = Tournament.query.get_or_404(tid)
    if not (can_manage_tournament(current_user, t)):
        abort(403)
    if request.method == 'POST':
        t.name        = request.form.get('name', '').strip()
        t.game        = request.form.get('game', '')
        t.type        = request.form.get('type', 'team')
        t.max_teams   = int(request.form.get('max_teams', 8))
        t.prize_pool  = request.form.get('prize_pool', '').strip()
        t.currency    = request.form.get('currency', t.currency)
        VALID_CURRENCIES = {'MDL', 'EUR', 'USD', 'RON'}
        if t.currency not in VALID_CURRENCIES:
            t.currency = 'MDL'
        if not t.prize_pool:
            t.prize_pool = 'Fara premiu'
        t.location_type = request.form.get('location_type', getattr(t, 'location_type', 'online'))
        t.platform    = request.form.get('platform', 'PC')
        t.region      = request.form.get('region', 'Europa')
        map_list = request.form.getlist('map_pool')
        if map_list and len(map_list) > 0 and map_list[0] != '':
            t.map_pool = ', '.join(map_list)
        else:
            t.map_pool = request.form.get('map_pool', '')
        perspective = request.form.get('perspective', 'FPP')
        t.badge_name  = request.form.get('badge_name', '')
        t.description = request.form.get('description', '')
        t.rules       = request.form.get('rules', '')
        t.format      = request.form.get('format', 'single_elimination')
        t.sponsor1_title = request.form.get('sponsor1_title', 'Prezentat de')
        t.sponsor2_title = request.form.get('sponsor2_title', 'Partener')
        t.sponsor1_link = request.form.get('sponsor1_link', '').strip()
        t.sponsor2_link = request.form.get('sponsor2_link', '').strip()
        t.header_sponsor1_title = request.form.get('header_sponsor1_title', 'Prezentat de')
        t.header_sponsor2_title = request.form.get('header_sponsor2_title', 'Partener')
        t.header_sponsor1_link = request.form.get('header_sponsor1_link', '').strip()
        t.header_sponsor2_link = request.form.get('header_sponsor2_link', '').strip()

        start_str = request.form.get('start_date', '')
        if start_str:
            parsed = None
            for fmt in ('%Y-%m-%dT%H:%M', '%Y-%m-%d'):
                try:
                    parsed = datetime.strptime(start_str, fmt)
                    break
                except ValueError:
                    pass
            if parsed:
                t.start_date = parsed
            else:
                flash('Formatul datei este invalid.', 'danger')
                return redirect(url_for('tournaments.edit', tid=tid))
                
        logo = request.files.get('logo')
        if logo and logo.filename:
            logo_fn = save_tournament_file(logo, folder='logos', size=(200, 200))
            t.logo_file = logo_fn
            
        bg = request.files.get('background')
        if bg and bg.filename:
            bg_fn = save_tournament_file(bg, folder='bgs', size=(1200, 400))
            t.bg_file = bg_fn

        sp1 = request.files.get('sponsor1')
        if sp1 and sp1.filename:
            sp1_fn = save_tournament_file(sp1, folder='sponsors', size=(400, 200))
            t.sponsor1_file = sp1_fn
            
        sp2 = request.files.get('sponsor2')
        if sp2 and sp2.filename:
            sp2_fn = save_tournament_file(sp2, folder='sponsors', size=(400, 200))
            t.sponsor2_file = sp2_fn

        hsp1 = request.files.get('header_sponsor1')
        if hsp1 and hsp1.filename:
            hsp1_fn = save_tournament_file(hsp1, folder='sponsors', size=(400, 200))
            t.header_sponsor1_file = hsp1_fn
            
        hsp2 = request.files.get('header_sponsor2')
        if hsp2 and hsp2.filename:
            hsp2_fn = save_tournament_file(hsp2, folder='sponsors', size=(400, 200))
            t.header_sponsor2_file = hsp2_fn

        if not _br_commit('editare turneu'):
            flash('Eroare la actualizare. Încearcă din nou.', 'danger')
            return redirect(url_for('tournaments.edit', tid=t.id))
        flash(f'Turneul "{t.name}" a fost actualizat!', 'success')
        return redirect(url_for('tournaments.detail', tid=t.id))
        
    return render_template('tournaments/edit.html', tournament=t)

@tournaments.route('/<int:tid>/inscriere', methods=['POST'])
@login_required
def register_team(tid):
    t = Tournament.query.get_or_404(tid)
    if t.status != 'registration':
        flash('Înregistrările sunt închise.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
    if t.is_full():
        flash('Turneul este complet!', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
        
    if t.type == 'solo':
        existing = TournamentParticipant.query.filter_by(tournament_id=tid, user_id=current_user.id).first()
        if existing:
            flash('Ești deja înscris!', 'warning')
            return redirect(url_for('tournaments.detail', tid=tid))
        p = TournamentParticipant(tournament_id=tid, user_id=current_user.id)
        db.session.add(p)
        if not _br_commit('înscriere solo turneu'):
            flash('Eroare la înscriere. Încearcă din nou.', 'danger')
            return redirect(url_for('tournaments.detail', tid=tid))
        
        from app.main.utils import log_activity
        log_activity(current_user.id, 'tournament_join', f'<span style="font-weight: 700; color: white;">{current_user.username}</span> s-a înscris la turneul <span style="color: var(--cyan); font-weight: 700;">{t.name}</span>!', '🛡️')
        
        flash('Te-ai înscris cu succes la turneu!', 'success')
        return redirect(url_for('tournaments.detail', tid=tid))
    else:
        team_id = request.form.get('team_id', type=int)
        if not team_id:
            flash('Selectează o echipă!', 'danger')
            return redirect(url_for('tournaments.detail', tid=tid))
            
        team = Team.query.get_or_404(team_id)
        
        # Check if user is leader or captain
        from app.models import TeamMember
        member = TeamMember.query.filter_by(team_id=team_id, user_id=current_user.id).first()
        if not member or member.role not in ['leader', 'captain']:
            flash('Doar liderul sau căpitanul echipei poate face înscrierea.', 'danger')
            return redirect(url_for('tournaments.detail', tid=tid))
            
        if team.game != t.game:
            flash(f'Echipa selectată trebuie să fie de {t.game.upper()} pentru acest turneu.', 'danger')
            return redirect(url_for('tournaments.detail', tid=tid))

        # Verificare roster: minim 4 titulari pentru a putea participa.
        if not team.has_full_lineup():
            flash(f'Echipa trebuie să aibă minim {team.MAX_STARTERS} titulari pentru a se înscrie. '
                  f'Acum are {team.starter_count()}.', 'danger')
            return redirect(url_for('tournaments.detail', tid=tid))

        existing = TournamentParticipant.query.filter_by(
            tournament_id=tid, team_id=team_id).first()
        if existing:
            flash('Echipa este deja înscrisă!', 'warning')
            return redirect(url_for('tournaments.detail', tid=tid))
            
        p = TournamentParticipant(tournament_id=tid, team_id=team_id)
        db.session.add(p)
        if not _br_commit('înscriere echipă turneu'):
            flash('Eroare la înscriere. Încearcă din nou.', 'danger')
            return redirect(url_for('tournaments.detail', tid=tid))
        
        from app.main.utils import log_activity
        log_activity(current_user.id, 'tournament_join', f'Echipa <span style="font-weight: 700; color: white;">{team.name}</span> s-a înscris la turneul <span style="color: var(--purple-l); font-weight: 700;">{t.name}</span>!', '🛡️')
        
        flash(f'Echipa "{team.name}" a fost înscrisă cu succes la turneu!', 'success')
        return redirect(url_for('tournaments.detail', tid=tid))

@tournaments.route('/<int:tid>/chat', methods=['POST'])
@login_required
def post_chat_message(tid):
    t = Tournament.query.get_or_404(tid)
    
    # Check authorization to post in chat
    is_allowed = False
    if can_manage_tournament(current_user, t):
        is_allowed = True
    else:
        # Check if staff
        from app.models import TournamentStaff
        if TournamentStaff.query.filter_by(tournament_id=tid, user_id=current_user.id).first():
            is_allowed = True
        # Check if participant (solo)
        elif t.type == 'solo':
            if TournamentParticipant.query.filter_by(tournament_id=tid, user_id=current_user.id).first():
                is_allowed = True
        # Check if participant (team member)
        else:
            user_teams = [mem.team_id for mem in current_user.memberships.all()]
            if user_teams and TournamentParticipant.query.filter(
                TournamentParticipant.tournament_id == tid,
                TournamentParticipant.team_id.in_(user_teams)
            ).first():
                is_allowed = True
                
    if not is_allowed:
        flash('Doar participanții și organizatorii pot trimite mesaje în chat.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))

    message_text = request.form.get('message', '').strip()
    if not message_text:
        flash('Mesajul nu poate fi gol.', 'warning')
        return redirect(url_for('tournaments.detail', tid=tid))
        
    import html
    sanitized_message = html.escape(message_text)
    msg = TournamentChatMessage(tournament_id=tid, user_id=current_user.id, message=sanitized_message)
    db.session.add(msg)
    _br_commit('mesaj chat turneu')
    
    # Award chat XP and grant achievement
    from app.main.utils import add_xp, grant_achievement
    add_xp(current_user.id, 20)
    grant_achievement(current_user.id, 'Guraliv')
    
    # Emit real-time message via Socket.IO
    from app import socketio
    socketio.emit('newTournamentMessage', {
        'username': current_user.username,
        'avatar': current_user.avatar_file,
        'message': msg.message,
        'time': msg.created_at.strftime('%H:%M')
    }, to=f"tournament_{tid}")
    
    return redirect(url_for('tournaments.detail', tid=tid))

@tournaments.route('/<int:tid>/start', methods=['POST'])
@login_required
def start_tournament(tid):
    t = Tournament.query.get_or_404(tid)
    if not (can_manage_tournament(current_user, t)):
        abort(403)
    if t.participant_count() < 2:
        flash('Trebuie minim 2 echipe înscrise!', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
    if t.format == 'battle_royale':
        if t.generate_br_groups():
            flash('Faza grupelor Battle Royale a fost generată!', 'success')
        else:
            flash('Eroare la generarea meciurilor BR.', 'danger')
    else:
        if t.generate_bracket():
            flash('Bracket generat! Turneul a început!', 'success')
        else:
            flash('Eroare la generarea bracket-ului.', 'danger')
    return redirect(url_for('tournaments.detail', tid=tid))

@tournaments.route('/meci/<int:mid>/scor', methods=['POST'])
@login_required
def update_score(mid):
    m = Match.query.get_or_404(mid)
    
    # Check permissions: admin, creator, or staff
    is_allowed = False
    if current_user.is_moderator or current_user.id == m.tournament.created_by:
        is_allowed = True
    else:
        from app.models import TournamentStaff
        if TournamentStaff.query.filter_by(tournament_id=m.tournament_id, user_id=current_user.id).first():
            is_allowed = True
            
    if not is_allowed:
        abort(403)
    
    try:
        return _do_update_score(m)
    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        flash(f'Eroare la salvarea scorului: {str(e)}', 'danger')
        return redirect(url_for('tournaments.detail', tid=m.tournament_id))

def _do_update_score(m):
    score1    = int(request.form.get('score1', 0))
    score2    = int(request.form.get('score2', 0))
    winner_id = int(request.form.get('winner_id') or 0)
    stream_url = request.form.get('stream_url', '').strip()
    
    scheduled_at_str = request.form.get('scheduled_at')
    if scheduled_at_str:
        try:
            m.scheduled_at = datetime.strptime(scheduled_at_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            pass
    
    import json
    best_of = m.tournament.best_of if m.tournament.best_of else 1
    selected_maps = m.veto_selected_maps()  # hărțile din veto, dacă există
    games_list = []
    if best_of > 1:
        for i in range(1, best_of + 1):
            s1 = request.form.get(f'map_{i}_score1')
            s2 = request.form.get(f'map_{i}_score2')
            if s1 and s2:
                entry = {
                    'map': i,
                    'score1': int(s1),
                    'score2': int(s2)
                }
                # Adăugăm numele hărții din veto (dacă veto-ul a fost făcut)
                if i <= len(selected_maps):
                    entry['map_name'] = selected_maps[i - 1]
                games_list.append(entry)
        m.games_data = json.dumps(games_list)
    else:
        m.games_data = '[]'
    
    m.score1    = score1
    m.score2    = score2
    m.stream_url = stream_url if stream_url else None
    if not winner_id:
        if not _br_commit('salvare scor parțial'):
            flash('Eroare la salvare. Încearcă din nou.', 'danger')
            return redirect(url_for('tournaments.detail', tid=m.tournament_id))
        flash('Data și scorul au fost salvate. (Meci nefinalizat)', 'success')
        return redirect(url_for('tournaments.detail', tid=m.tournament_id))

    if m.tournament.type == 'solo':
        m.winner_user_id = winner_id
        win_id = winner_id
    else:
        m.winner_id = winner_id
        win_id = winner_id
        
    was_finished = m.status == 'finished'
    m.status    = 'finished'
    m.played_at = datetime.now(timezone.utc)
    
    # Emit score update via Socket.IO
    from app import socketio
    socketio.emit('match_score_updated', {
        'match_id': m.id,
        'score1': m.score1,
        'score2': m.score2,
        'status': m.status
    })
    
    if not was_finished:
        # Plata pariurilor GP (extras în helper pentru lizibilitate)
        _resolve_match_bets(m, win_id)

        def update_elo(winner, loser):
            K = 32
            w_elo = winner.elo_rating or 1000
            l_elo = loser.elo_rating or 1000
            exp_w = 1 / (1 + 10 ** ((l_elo - w_elo) / 400))
            exp_l = 1 / (1 + 10 ** ((w_elo - l_elo) / 400))
            winner.elo_rating = int(w_elo + K * (1 - exp_w))
            loser.elo_rating = int(l_elo + K * (0 - exp_l))
            winner.current_win_streak = (winner.current_win_streak or 0) + 1
            if winner.current_win_streak > (winner.highest_win_streak or 0):
                winner.highest_win_streak = winner.current_win_streak
            loser.current_win_streak = 0

        if m.tournament.type == 'solo':
            if m.user1 and m.user2:
                if win_id == m.user1_id:
                    update_elo(m.user1, m.user2)
                    m.user1.wins = (m.user1.wins or 0) + 1
                    m.user2.losses = (m.user2.losses or 0) + 1
                else:
                    update_elo(m.user2, m.user1)
                    m.user2.wins = (m.user2.wins or 0) + 1
                    m.user1.losses = (m.user1.losses or 0) + 1
            else:
                if win_id == m.user1_id and m.user1:
                    m.user1.wins = (m.user1.wins or 0) + 1
                elif win_id == m.user2_id and m.user2:
                    m.user2.wins = (m.user2.wins or 0) + 1
        else:
            if m.team1 and m.team2:
                if win_id == m.team1_id:
                    update_elo(m.team1, m.team2)
                    m.team1.wins = (m.team1.wins or 0) + 1
                    m.team2.losses = (m.team2.losses or 0) + 1
                    for mem in m.team1.members:
                        if mem.user: 
                            mem.user.wins = (mem.user.wins or 0) + 1
                            mem.user.current_win_streak = (mem.user.current_win_streak or 0) + 1
                            if mem.user.current_win_streak > (mem.user.highest_win_streak or 0): mem.user.highest_win_streak = mem.user.current_win_streak
                    for mem in m.team2.members:
                        if mem.user: 
                            mem.user.losses = (mem.user.losses or 0) + 1
                            mem.user.current_win_streak = 0
                else:
                    update_elo(m.team2, m.team1)
                    m.team2.wins = (m.team2.wins or 0) + 1
                    m.team1.losses = (m.team1.losses or 0) + 1
                    for mem in m.team2.members:
                        if mem.user: 
                            mem.user.wins = (mem.user.wins or 0) + 1
                            mem.user.current_win_streak = (mem.user.current_win_streak or 0) + 1
                            if mem.user.current_win_streak > (mem.user.highest_win_streak or 0): mem.user.highest_win_streak = mem.user.current_win_streak
                    for mem in m.team1.members:
                        if mem.user: 
                            mem.user.losses = (mem.user.losses or 0) + 1
                            mem.user.current_win_streak = 0
            else:
                if win_id == m.team1_id and m.team1:
                    m.team1.wins = (m.team1.wins or 0) + 1
                elif win_id == m.team2_id and m.team2:
                    m.team2.wins = (m.team2.wins or 0) + 1
    
    # Avansare automata in bracket (Single Elimination / Knockout Stage)
    if m.round == 0 and m.tournament.format == 'groups_knockout':
        # Verificam daca s-au terminat toate meciurile de grupa
        round_matches = Match.query.filter_by(tournament_id=m.tournament_id, round=0).all()
        all_finished = all([rm.status == 'finished' for rm in round_matches])
        if all_finished:
            # Guard: nu genera knockout daca exista deja meciuri de runda 1
            existing_r1 = Match.query.filter_by(tournament_id=m.tournament_id, round=1).count()
            if existing_r1 == 0:
                m.tournament.generate_knockout_stage()
                flash('Faza grupelor s-a terminat! S-a generat tabloul eliminatoriu.', 'success')
    elif m.tournament.format in ['single_elimination', 'groups_knockout', 'double_elimination', 'swiss', 'round_robin']:
        current_round_matches = Match.query.filter_by(
            tournament_id=m.tournament_id,
            round=m.round
        ).count()
        
        if current_round_matches == 1:
            # Este finala! Setează câștigătorul turneului
            from app.main.utils import grant_achievement, grant_badge, add_xp
            if m.tournament.type == 'solo':
                m.tournament.winner_user_id = win_id
                from app.models import User
                win_user = User.query.get(win_id)
                if win_user and not was_finished:
                    win_user.trophies_count = (win_user.trophies_count or 0) + 1
                grant_achievement(win_id, 'Campion')
                grant_badge(win_id, m.tournament.badge_name)
                add_xp(win_id, 500)
            else:
                m.tournament.winner_team_id = win_id
                from app.models import Team
                win_team = Team.query.get(win_id)
                if win_team:
                    if not was_finished:
                        win_team.trophies_count = (win_team.trophies_count or 0) + 1
                    for mem in win_team.members:
                        if not was_finished and mem.user:
                            mem.user.trophies_count = (mem.user.trophies_count or 0) + 1
                        grant_achievement(mem.user_id, 'Campion')
                        grant_badge(mem.user_id, m.tournament.badge_name)
                        add_xp(mem.user_id, 500)
            
            # Invalidate cache so leaderboards update automatically
            from app import cache
            cache.clear()

            m.tournament.status = 'finished'
        else:
            # Nu e finala, avansăm câștigătorul
            next_round = m.round + 1
            next_match_number = (m.match_number + 1) // 2
            
            # Căutăm sau creăm meciul următor
            next_match = Match.query.filter_by(
                tournament_id=m.tournament_id,
                round=next_round,
                match_number=next_match_number
            ).first()
            
            if not next_match:
                next_match = Match(
                    tournament_id=m.tournament_id,
                    round=next_round,
                    match_number=next_match_number,
                    status='pending'
                )
                db.session.add(next_match)
                db.session.flush()
                
            if m.match_number % 2 != 0:
                # Număr meci impar -> Poziția 1
                if m.tournament.type == 'solo':
                    next_match.user1_id = win_id
                else:
                    next_match.team1_id = win_id
            else:
                # Număr meci par -> Poziția 2
                if m.tournament.type == 'solo':
                    next_match.user2_id = win_id
                else:
                    next_match.team2_id = win_id

            # Notificare de avansare în runda următoare
            if not was_finished:
                from app.main.utils import create_notification
                advance_uids = []
                if m.tournament.type == 'solo':
                    advance_uids = [win_id]
                else:
                    from app.models import Team as _Team
                    win_team_obj = _Team.query.get(win_id)
                    if win_team_obj:
                        advance_uids = [mem.user_id for mem in win_team_obj.members]
                for auid in advance_uids:
                    if auid:
                        create_notification(
                            auid,
                            title='⬆️ Ai avansat în turneu!',
                            message=f'Felicitări! Ai avansat în runda următoare a turneului {m.tournament.name}.',
                            type='success',
                            action_url=url_for('tournaments.bracket', tid=m.tournament_id)
                        )
    # Grant General Achievements and XP
    from app.main.utils import grant_achievement, add_xp
    users_to_check = []
    winners = []
    if m.tournament.type == 'solo':
        users_to_check = [m.user1_id, m.user2_id]
        if m.winner_user_id:
            winners = [m.winner_user_id]
    else:
        if m.team1:
            team1_mems = [mem.user_id for mem in m.team1.members]
            users_to_check.extend(team1_mems)
            if m.winner_id == m.team1_id:
                winners = team1_mems
        if m.team2:
            team2_mems = [mem.user_id for mem in m.team2.members]
            users_to_check.extend(team2_mems)
            if m.winner_id == m.team2_id:
                winners = team2_mems
            
    for uid in users_to_check:
        if uid:
            # Match play XP
            add_xp(uid, 100)
            
            # Match win XP
            if uid in winners:
                add_xp(uid, 150)
                
            grant_achievement(uid, 'Primul Pas')
            m_count = Match.query.filter(
                ((Match.user1_id == uid) | (Match.user2_id == uid)) & 
                (Match.status == 'finished')
            ).count()
            if m_count >= 10:
                grant_achievement(uid, 'Veteran')
            if m_count >= 50:
                grant_achievement(uid, 'Maestru')
            if m_count >= 100:
                grant_achievement(uid, 'Legendă')

            # Achievements de win streak (pe baza streak-ului curent al userului)
            u_obj = User.query.get(uid)
            if u_obj and (u_obj.current_win_streak or 0) >= 5:
                grant_achievement(uid, 'În Formă')
            if u_obj and (u_obj.current_win_streak or 0) >= 10:
                grant_achievement(uid, 'De Neoprit')

            # Notificare automată de rezultat pentru participanți (doar la
            # prima finalizare, ca să nu spamăm la corecții de scor).
            if not was_finished:
                from app.main.utils import create_notification
                if uid in winners:
                    create_notification(
                        uid,
                        title='🏆 Ai câștigat meciul!',
                        message=f'Felicitări! Ai câștigat meciul tău din turneul {m.tournament.name}.',
                        type='success',
                        action_url=url_for('tournaments.match_detail', mid=m.id)
                    )
                else:
                    create_notification(
                        uid,
                        title='Rezultat înregistrat',
                        message=f'Rezultatul meciului tău din turneul {m.tournament.name} a fost înregistrat.',
                        type='info',
                        action_url=url_for('tournaments.match_detail', mid=m.id)
                    )
                    
    # Send Discord Notification
    from app.main.utils import send_discord_webhook, log_activity
    t1_name = m.team1.name if m.team1 else (m.user1.username if m.user1 else 'TBD')
    t2_name = m.team2.name if m.team2 else (m.user2.username if m.user2 else 'TBD')
    
    msg = f'<span style="font-weight: 700; color: white;">{t1_name}</span> a învins <span style="font-weight: 700; color: white;">{t2_name}</span> cu scorul de <span style="color: var(--cyan); font-weight: 700;">{m.score1}-{m.score2}</span>!'
    log_activity(None, 'match_finish', msg, '⚔️')
    
    send_discord_webhook(f"🏁 **Meci Finalizat!**\n{t1_name} **{m.score1} - {m.score2}** {t2_name}\nTurneu: {m.tournament.name}")
                    
    from app import cache
    cache.clear()

    if not _br_commit('actualizare scor meci'):
        flash('Eroare la salvarea scorului. Încearcă din nou.', 'danger')
        return redirect(url_for('tournaments.detail', tid=m.tournament_id))
    flash('Scorul a fost actualizat!', 'success')
    return redirect(url_for('tournaments.detail', tid=m.tournament_id))

@tournaments.route('/meci/<int:mid>')
def match_detail(mid):
    m = Match.query.get_or_404(mid)
    
    # Calculate votes
    from app.models import MatchVote, TournamentParticipant
    votes1 = MatchVote.query.filter_by(match_id=mid, vote_for=1).count()
    votes2 = MatchVote.query.filter_by(match_id=mid, vote_for=2).count()
    total_votes = votes1 + votes2
    
    percent1 = int(votes1 / total_votes * 100) if total_votes > 0 else 50
    percent2 = int(votes2 / total_votes * 100) if total_votes > 0 else 50
    
    user_vote = None
    if current_user.is_authenticated:
        v = MatchVote.query.filter_by(match_id=mid, user_id=current_user.id).first()
        if v:
            user_vote = v.vote_for
            
    participants = TournamentParticipant.query.filter_by(tournament_id=m.tournament_id).all()
    
    import json
    games_data = []
    if m.games_data and m.games_data != '[]':
        try:
            games_data = json.loads(m.games_data)
        except (json.JSONDecodeError, TypeError, ValueError):
            pass
            
    return render_template('tournaments/match_detail.html', match=m,
                           votes1=votes1, votes2=votes2, total_votes=total_votes,
                           percent1=percent1, percent2=percent2, user_vote=user_vote,
                           participants=participants, games_data=games_data,
                           veto_maps=m.veto_selected_maps())

def get_user_votes_count(uid):
    from app.models import Match, MatchVote, Tournament, TeamMember
    from app import db
    
    # 1. Votes on solo matches where user is player 1 and vote_for = 1
    solo1 = db.session.query(MatchVote).join(Match).join(Tournament).filter(
        Tournament.type == 'solo',
        Match.user1_id == uid,
        MatchVote.vote_for == 1
    ).count()
    
    # 2. Votes on solo matches where user is player 2 and vote_for = 2
    solo2 = db.session.query(MatchVote).join(Match).join(Tournament).filter(
        Tournament.type == 'solo',
        Match.user2_id == uid,
        MatchVote.vote_for == 2
    ).count()
    
    # 3. Votes on team matches where user's team is team 1 and vote_for = 1
    user_team_ids = [m.team_id for m in TeamMember.query.filter_by(user_id=uid).all()]
    team1 = 0
    team2 = 0
    if user_team_ids:
        team1 = db.session.query(MatchVote).join(Match).join(Tournament).filter(
            Tournament.type != 'solo',
            Match.team1_id.in_(user_team_ids),
            MatchVote.vote_for == 1
        ).count()
        
        team2 = db.session.query(MatchVote).join(Match).join(Tournament).filter(
            Tournament.type != 'solo',
            Match.team2_id.in_(user_team_ids),
            MatchVote.vote_for == 2
        ).count()
        
    return solo1 + solo2 + team1 + team2

@tournaments.route('/meci/<int:mid>/voteaza', methods=['POST'])
@login_required
def vote_match(mid):
    m = Match.query.get_or_404(mid)
    if m.status == 'finished':
        flash('Meciul s-a terminat, nu mai poți vota.', 'warning')
        return redirect(url_for('tournaments.match_detail', mid=mid))
        
    vote_for = request.form.get('vote_for', type=int)
    
    if vote_for not in [1, 2]:
        flash('Vot invalid.', 'danger')
        return redirect(url_for('tournaments.match_detail', mid=mid))
        
    bet_amount = request.form.get('bet_amount', type=int) or 0
    if bet_amount < 0:
        flash('Suma invalidă.', 'danger')
        return redirect(url_for('tournaments.match_detail', mid=mid))
        
    if bet_amount > 0 and (current_user.coins is None or current_user.coins < bet_amount):
        flash('Nu ai suficiente puncte GP pentru acest pariu!', 'danger')
        return redirect(url_for('tournaments.match_detail', mid=mid))
    
    from app.models import MatchVote
    existing = MatchVote.query.filter_by(match_id=mid, user_id=current_user.id).first()
    
    if existing:
        flash('Ai plasat deja o predicție pentru acest meci și nu mai poate fi schimbată!', 'danger')
        return redirect(url_for('tournaments.match_detail', mid=mid))
        
    # Extrage suma din cont
    if bet_amount > 0:
        current_user.coins = (current_user.coins or 0) - bet_amount
        
    v = MatchVote(match_id=mid, user_id=current_user.id, vote_for=vote_for, bet_amount=bet_amount)
    db.session.add(v)
    if not _br_commit('vot meci'):
        flash('Eroare la înregistrarea votului. Încearcă din nou.', 'danger')
        return redirect(url_for('tournaments.match_detail', mid=mid))
    
    if bet_amount > 0:
        flash(f'Pariul tău de {bet_amount} GP a fost plasat cu succes!', 'success')
    else:
        flash('Votul tău gratuit a fost înregistrat!', 'success')
        
    # Award +50 XP for voting
    from app.main.utils import add_xp
    add_xp(current_user.id, 50)
        
    # Check Heart Collector achievement
    recipients = []
    if vote_for == 1:
        if m.tournament.type == 'solo':
            if m.user1_id:
                recipients = [m.user1_id]
        else:
            if m.team1:
                recipients = [mem.user_id for mem in m.team1.members]
    elif vote_for == 2:
        if m.tournament.type == 'solo':
            if m.user2_id:
                recipients = [m.user2_id]
        else:
            if m.team2:
                recipients = [mem.user_id for mem in m.team2.members]
                
    for uid in recipients:
        if uid:
            total_votes = get_user_votes_count(uid)
            if total_votes >= 5:
                from app.main.utils import grant_achievement
                grant_achievement(uid, 'Colecționar de Inimi')
                
    return redirect(url_for('tournaments.match_detail', mid=mid))
@tournaments.route('/meci/<int:mid>/raporteaza', methods=['POST'])
@login_required
def report_match(mid):
    m = Match.query.get_or_404(mid)
    reason = request.form.get('reason')
    description = request.form.get('description')
    
    from app.models import MatchReport
    report = MatchReport(match_id=mid, user_id=current_user.id, reason=reason, description=description)
    db.session.add(report)
    _br_commit('raport meci')
    
    flash('Raportul a fost trimis! Un administrator îl va analiza.', 'success')
    return redirect(url_for('tournaments.match_detail', mid=mid))

@tournaments.route('/<int:tid>/staff/adauga', methods=['POST'])
@login_required
def add_staff(tid):
    t = Tournament.query.get_or_404(tid)
    if not (can_manage_tournament(current_user, t)):
        flash('Nu ai permisiunea de a adăuga staff.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))

    username = request.form.get('username')
    role = request.form.get('role')
    
    from app.models import User, TournamentStaff
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('Utilizatorul nu a fost găsit.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
        
    existing = TournamentStaff.query.filter_by(tournament_id=tid, user_id=user.id).first()
    if existing:
        flash('Acest utilizator face deja parte din staff.', 'warning')
        return redirect(url_for('tournaments.detail', tid=tid))
        
    staff = TournamentStaff(tournament_id=tid, user_id=user.id, role=role)
    db.session.add(staff)
    if not _br_commit('adăugare staff'):
        flash('Eroare la salvare. Încearcă din nou.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
    flash(f'{user.username} a fost adăugat ca {role}!', 'success')
    return redirect(url_for('tournaments.detail', tid=tid))

@tournaments.route('/<int:tid>/staff/<int:staff_id>/sterge', methods=['POST'])
@login_required
def remove_staff(tid, staff_id):
    t = Tournament.query.get_or_404(tid)
    if not (can_manage_tournament(current_user, t)):
        flash('Nu ai permisiunea.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
        
    from app.models import TournamentStaff
    staff = TournamentStaff.query.get_or_404(staff_id)
    if staff.tournament_id != tid:
        flash('Eroare.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
        
    db.session.delete(staff)
    if not _br_commit('ștergere staff'):
        flash('Eroare la salvare. Încearcă din nou.', 'danger')
        return redirect(url_for('tournaments.detail', tid=tid))
    flash('Membrul staff a fost șters.', 'info')
    return redirect(url_for('tournaments.detail', tid=tid))


@tournaments.route('/br_meci/<int:mid>')
def br_match_detail(mid):
    from app.models import BRMatch, BRMatchScore
    from app import db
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
    if current_user.is_moderator or current_user.id == m.tournament.created_by:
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
        
    if not _br_commit('actualizare scor BR'):
        flash('Eroare la salvarea scorului. Încearcă din nou.', 'danger')
        return redirect(url_for('tournaments.br_match_detail', mid=mid))
    flash('Scorurile meciului Battle Royale au fost salvate!', 'success')
    return redirect(url_for('tournaments.br_match_detail', mid=mid))


@tournaments.route('/<int:tid>/brmatch/<int:mid>/edit', methods=['GET', 'POST'])
@login_required
def admin_brmatch(tid, mid):
    t = Tournament.query.get_or_404(tid)
    if not (can_manage_tournament(current_user, t)):
        abort(403)
        
    from app.models import BRMatch, BRMatchScore
    match = BRMatch.query.filter_by(id=mid, tournament_id=tid).first_or_404()
    
    if request.method == 'POST':
        points_map = {1: 10, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2, 7: 1, 8: 1}
        
        for score in match.scores:
            placement_key = f'placement_{score.id}'
            kills_key = f'kills_{score.id}'
            
            placement_val = request.form.get(placement_key)
            kills_val = request.form.get(kills_key)
            
            if placement_val and placement_val.isdigit():
                score.placement = int(placement_val)
                score.placement_points = points_map.get(score.placement, 0)
            else:
                score.placement = None
                score.placement_points = 0
                
            if kills_val and kills_val.isdigit():
                score.kills = int(kills_val)
            else:
                score.kills = 0
                
            score.total_points = score.placement_points + score.kills
            
        match.status = 'finished'
        if not _br_commit('scor BR'):
            flash('Eroare la salvarea scorului. Încearcă din nou.', 'danger')
            return redirect(url_for('tournaments.admin_brmatch', tid=tid, mid=mid))
        flash('Rezultatele meciului au fost salvate!', 'success')
        return redirect(url_for('tournaments.bracket', tid=tid))
        
    return render_template('tournaments/admin_brmatch.html', tournament=t, match=match)


# ─── VETO DE HĂRȚI (interactiv, live) ──────────────────────────────────

def _is_match_captain(match, user):
    """Verifică dacă userul e căpitan/lider la una dintre echipele meciului."""
    from app.models import TeamMember
    if not user.is_authenticated:
        return (False, None)
    for team_id in (match.team1_id, match.team2_id):
        if not team_id:
            continue
        m = TeamMember.query.filter_by(team_id=team_id, user_id=user.id).first()
        if m and m.role in ('leader', 'captain'):
            return (True, team_id)
    return (False, None)


@tournaments.route('/meci/<int:mid>/veto')
@login_required
def map_veto(mid):
    """Pagina de veto interactiv pentru un meci."""
    m = Match.query.get_or_404(mid)

    # Veto-ul are sens doar pentru meciuri pe echipe cu ambii participanți
    if not m.team1_id or not m.team2_id:
        flash('Veto-ul e disponibil doar după ce ambele echipe sunt stabilite.', 'warning')
        return redirect(url_for('tournaments.match_detail', mid=mid))

    if not m.veto_map_pool():
        flash('Acest turneu nu are un map pool definit.', 'warning')
        return redirect(url_for('tournaments.match_detail', mid=mid))

    is_captain, my_team_id = _is_match_captain(m, current_user)
    return render_template('tournaments/veto.html', match=m,
                           veto_state=m.veto_state(),
                           is_captain=is_captain, my_team_id=my_team_id)


@tournaments.route('/meci/<int:mid>/veto/actiune', methods=['POST'])
@login_required
def map_veto_action(mid):
    """Procesează o acțiune de veto (ban/pick). Apelat prin fetch + emite SocketIO."""
    from flask import jsonify
    from app.models import MapVeto
    from app import socketio

    m = Match.query.get_or_404(mid)
    map_name = request.form.get('map_name', '').strip()

    # 1. Verificări de permisiune
    is_captain, my_team_id = _is_match_captain(m, current_user)
    if not (is_captain or current_user.is_admin):
        return jsonify(error='Doar căpitanii pot face veto.'), 403

    if m.veto_is_complete():
        return jsonify(error='Veto-ul s-a încheiat deja.'), 400

    # 2. Verificăm că e rândul echipei corecte (adminul poate sări peste)
    current_team = m.veto_current_team_id()
    if not current_user.is_admin and my_team_id != current_team:
        return jsonify(error='Nu e rândul echipei tale.'), 403

    # 3. Verificăm că harta e disponibilă
    if map_name not in m.veto_available_maps():
        return jsonify(error='Harta nu este disponibilă.'), 400

    # 4. Înregistrăm acțiunea
    step = m.veto_done_steps()
    action = m.veto_current_action()
    veto = MapVeto(match_id=m.id, step=step, action=action,
                   map_name=map_name, team_id=current_team)
    db.session.add(veto)

    # 5. Dacă a rămas o singură hartă după acest pas, o marcăm decider
    if not _br_commit('actiune veto'):
        return jsonify(error='Eroare la salvare.'), 500

    # Re-verificăm: dacă veto-ul s-a încheiat și a rămas exact o hartă liberă
    if m.veto_is_complete():
        remaining = m.veto_available_maps()
        if remaining:
            decider = MapVeto(match_id=m.id, step=len(m.VETO_SEQUENCE),
                              action='decider', map_name=remaining[0], team_id=None)
            db.session.add(decider)
            _br_commit('decider veto')

    # 6. Emitem noua stare către toți cei din camera meciului
    new_state = m.veto_state()
    socketio.emit('vetoUpdate', new_state, to=f'match_{m.id}')

    return jsonify(success=True, state=new_state)


@tournaments.route('/meci/<int:mid>/veto/timeout', methods=['POST'])
@login_required
def map_veto_timeout(mid):
    """
    Apelat când timer-ul expiră pe client. Banează/alege automat prima hartă
    disponibilă pentru echipa care era la rând. Idempotent — dacă altcineva
    a acționat deja între timp, întoarce pur și simplu starea curentă.
    """
    from flask import jsonify
    from app.models import MapVeto
    from app import socketio

    m = Match.query.get_or_404(mid)

    # Doar participanții la meci sau adminul pot declanșa timeout-ul
    is_captain, _ = _is_match_captain(m, current_user)
    if not (is_captain or current_user.is_admin):
        return jsonify(error='Neautorizat.'), 403

    if m.veto_is_complete():
        return jsonify(success=True, state=m.veto_state())

    available = m.veto_available_maps()
    if not available:
        return jsonify(success=True, state=m.veto_state())

    # Acțiune automată: prima hartă disponibilă
    step = m.veto_done_steps()
    action = m.veto_current_action()
    current_team = m.veto_current_team_id()
    auto_map = available[0]

    veto = MapVeto(match_id=m.id, step=step, action=action,
                   map_name=auto_map, team_id=current_team)
    db.session.add(veto)
    if not _br_commit('timeout veto'):
        return jsonify(error='Eroare la salvare.'), 500

    # Decider automat dacă s-a încheiat
    if m.veto_is_complete():
        remaining = m.veto_available_maps()
        if remaining:
            decider = MapVeto(match_id=m.id, step=len(m.VETO_SEQUENCE),
                              action='decider', map_name=remaining[0], team_id=None)
            db.session.add(decider)
            _br_commit('decider veto timeout')

    new_state = m.veto_state()
    new_state['auto'] = True  # marcaj că ultima acțiune a fost automată
    socketio.emit('vetoUpdate', new_state, to=f'match_{m.id}')
    return jsonify(success=True, state=new_state)
