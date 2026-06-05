from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.admin import admin
from app.models import User, Tournament, Team, Match, TournamentParticipant
from app import db
from app.games_config import GAMES
from app.permissions import role_required
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


def _admin_commit(context='operațiune admin'):
    """Commit cu try/except + rollback + logging. Returnează True/False."""
    try:
        db.session.commit()
        return True
    except Exception as exc:
        db.session.rollback()
        logger.error('DB commit eșuat [%s]: %s', context, exc, exc_info=True)
        return False


def log_admin_action(action, target_type='', target_id=None, details=''):
    """
    Înregistrează o acțiune administrativă în jurnal.
    Se adaugă în sesiune (commit-ul îl face apelantul, împreună cu acțiunea).
    """
    from app.models import AdminLog
    entry = AdminLog(
        admin_id=current_user.id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details[:255] if details else ''
    )
    db.session.add(entry)


def _user_action_redirect(uid):
    """Redirect după o acțiune pe user: la detaliu dacă s-a cerut, altfel la listă."""
    if request.form.get('return_to') == 'detail':
        return redirect(url_for('admin.user_detail', uid=uid))
    return redirect(url_for('admin.list_users'))


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated

@admin.route('/')
@login_required
@admin_required
def dashboard():
    from app.models import MatchReport, Activity, AdminLog
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    online_threshold = now - timedelta(minutes=5)

    stats = {
        'users':       User.query.count(),
        'tournaments': Tournament.query.count(),
        'teams':       Team.query.count(),
        'matches':     Match.query.count(),
        # Statistici suplimentare
        'users_today':      User.query.filter(User.created_at >= today_start).count(),
        'online_now':       User.query.filter(User.last_seen >= online_threshold).count(),
        'active_tournaments': Tournament.query.filter(Tournament.status == 'ongoing').count(),
        'open_reports':     MatchReport.query.filter(MatchReport.status == 'pending').count(),
        'banned_users':     User.query.filter(User.is_banned == True).count(),
        'live_matches':     Match.query.filter(Match.status == 'live').count(),
    }

    # Top 5 jocuri după numărul de turnee
    from sqlalchemy import func
    top_games_raw = db.session.query(
        Tournament.game, func.count(Tournament.id).label('cnt')
    ).group_by(Tournament.game).order_by(func.count(Tournament.id).desc()).limit(5).all()
    top_games = [{'game': GAMES.get(g, {}).get('name', g), 'count': c} for g, c in top_games_raw]

    # Chart data (last 7 days)
    chart_labels = []
    chart_users = []
    chart_matches = []
    for i in range(6, -1, -1):
        d = now - timedelta(days=i)
        day_start = d.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = d.replace(hour=23, minute=59, second=59, microsecond=999999)
        chart_labels.append(d.strftime('%a'))
        chart_users.append(User.query.filter(User.created_at >= day_start, User.created_at <= day_end).count())
        chart_matches.append(Match.query.filter(Match.played_at >= day_start, Match.played_at <= day_end).count())

    activities = Activity.query.order_by(Activity.created_at.desc()).limit(10).all()
    recent_admin_logs = AdminLog.query.order_by(AdminLog.created_at.desc()).limit(5).all()

    return render_template('admin/dashboard.html',
                           stats=stats,
                           top_games=top_games,
                           chart_labels=chart_labels,
                           chart_users=chart_users,
                           chart_matches=chart_matches,
                           activities=activities,
                           recent_admin_logs=recent_admin_logs)


@admin.route('/vanzari')
@login_required
@admin_required
def sales_stats():
    """Statistici de vânzări din magazin (pe baza ShopTransaction)."""
    from app.models import ShopTransaction
    from sqlalchemy import func
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=7)

    # Statistici sumare
    total_revenue = db.session.query(func.coalesce(func.sum(ShopTransaction.price), 0)).scalar()
    total_sales = ShopTransaction.query.count()
    revenue_today = db.session.query(func.coalesce(func.sum(ShopTransaction.price), 0))\
        .filter(ShopTransaction.created_at >= today_start).scalar()
    sales_week = ShopTransaction.query.filter(ShopTransaction.created_at >= week_start).count()
    avg_sale = round(total_revenue / total_sales) if total_sales > 0 else 0

    stats = {
        'total_revenue': total_revenue,
        'total_sales': total_sales,
        'revenue_today': revenue_today,
        'sales_week': sales_week,
        'avg_sale': avg_sale,
    }

    # Top articole vândute (după număr de vânzări)
    top_items_raw = db.session.query(
        ShopTransaction.item_name,
        func.count(ShopTransaction.id).label('cnt'),
        func.sum(ShopTransaction.price).label('revenue')
    ).group_by(ShopTransaction.item_name)\
     .order_by(func.count(ShopTransaction.id).desc()).limit(10).all()
    top_items = [{'name': n, 'count': c, 'revenue': r} for n, c, r in top_items_raw]

    # Vânzări pe categorie (tip)
    by_category_raw = db.session.query(
        ShopTransaction.item_type,
        func.count(ShopTransaction.id).label('cnt'),
        func.sum(ShopTransaction.price).label('revenue')
    ).group_by(ShopTransaction.item_type)\
     .order_by(func.sum(ShopTransaction.price).desc()).all()
    cat_names = {
        'badge': 'Insigne', 'profile_color': 'Culori', 'profile_font': 'Fonturi Nume',
        'site_font': 'Fonturi Site', 'profile_animation': 'Animații',
        'profile_frame': 'Rame', 'profile_banner_style': 'Bannere', 'banner_frame': 'Rame Banner',
    }
    by_category = [{'name': cat_names.get(t, t or '—'), 'count': c, 'revenue': r}
                   for t, c, r in by_category_raw]

    # Venit pe ultimele 7 zile (pentru grafic)
    chart_labels = []
    chart_revenue = []
    for i in range(6, -1, -1):
        d = now - timedelta(days=i)
        day_start = d.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = d.replace(hour=23, minute=59, second=59, microsecond=999999)
        rev = db.session.query(func.coalesce(func.sum(ShopTransaction.price), 0))\
            .filter(ShopTransaction.created_at >= day_start,
                    ShopTransaction.created_at <= day_end).scalar()
        chart_labels.append(d.strftime('%a'))
        chart_revenue.append(int(rev))

    # Ultimele tranzacții
    recent = db.session.query(ShopTransaction, User)\
        .join(User, ShopTransaction.user_id == User.id)\
        .order_by(ShopTransaction.created_at.desc()).limit(15).all()
    recent_sales = [{'txn': t, 'user': u} for t, u in recent]

    return render_template('admin/sales_stats.html',
                           stats=stats,
                           top_items=top_items,
                           by_category=by_category,
                           chart_labels=chart_labels,
                           chart_revenue=chart_revenue,
                           recent_sales=recent_sales)


@admin.route('/audit-log')
@login_required
@admin_required
def audit_log():
    """Jurnalul complet de acțiuni administrative."""
    from app.models import AdminLog
    try:
        page = int(request.args.get('page', 1))
    except (ValueError, TypeError):
        page = 1
    action_filter = request.args.get('action', '').strip()

    query = AdminLog.query
    if action_filter:
        query = query.filter(AdminLog.action == action_filter)

    pagination = query.order_by(AdminLog.created_at.desc()).paginate(
        page=page, per_page=40, error_out=False)

    # Lista de tipuri de acțiuni pentru filtru
    from sqlalchemy import distinct
    action_types = [a[0] for a in db.session.query(distinct(AdminLog.action)).all()]

    return render_template('admin/audit_log.html',
                           logs=pagination.items,
                           pagination=pagination,
                           action_types=action_types,
                           action_filter=action_filter)


@admin.route('/broadcast', methods=['POST'])
@login_required
@admin_required
def broadcast():
    from flask import request, jsonify
    from app import socketio
    
    data = request.get_json()
    message = data.get('message', '').strip()
    if message:
        socketio.emit('admin_broadcast', {'message': message})
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'Empty message'}), 400

@admin.route('/users')
@login_required
@role_required('moderator')
def list_users():
    # Căutare după username/email + filtrare după status
    q = request.args.get('q', '').strip()
    filter_by = request.args.get('filter', 'all')  # all | admins | banned
    try:
        page = int(request.args.get('page', 1))
    except (ValueError, TypeError):
        page = 1

    query = User.query
    if q:
        like = f'%{q}%'
        query = query.filter(db.or_(User.username.ilike(like), User.email.ilike(like)))
    if filter_by == 'admins':
        query = query.filter(User.is_admin == True)
    elif filter_by == 'banned':
        query = query.filter(User.is_banned == True)

    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=25, error_out=False)

    return render_template('admin/users.html',
                           users=pagination.items,
                           pagination=pagination,
                           q=q, filter_by=filter_by)


@admin.route('/user/<int:uid>')
@login_required
@admin_required
def user_detail(uid):
    """Pagină de detaliu complet pentru un utilizator."""
    from app.models import AdminLog, MatchReport
    user = User.query.get_or_404(uid)

    # Echipele userului
    teams = [m.team for m in user.memberships.all() if m.team]

    # Turneele la care participă
    tournaments = [p.tournament for p in user.tournaments_participated if p.tournament]

    # Rapoartele făcute DE acest user
    reports_made = MatchReport.query.filter_by(user_id=uid).order_by(
        MatchReport.created_at.desc()).limit(10).all()

    # Acțiunile admin care vizează acest user (din audit log)
    moderation_history = AdminLog.query.filter_by(
        target_type='user', target_id=uid).order_by(
        AdminLog.created_at.desc()).limit(20).all()

    # Statistici rapide
    total_matches = (user.wins or 0) + (user.losses or 0)
    win_rate = round((user.wins or 0) / total_matches * 100) if total_matches > 0 else 0

    return render_template('admin/user_detail.html',
                           user=user,
                           teams=teams,
                           tournaments=tournaments,
                           reports_made=reports_made,
                           moderation_history=moderation_history,
                           total_matches=total_matches,
                           win_rate=win_rate,
                           games=GAMES)


@admin.route('/user/<int:uid>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def toggle_admin(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash('Nu poți modifica propriile drepturi!', 'danger')
    else:
        user.is_admin = not user.is_admin
        status = 'Admin' if user.is_admin else 'User'
        log_admin_action('toggle_admin', 'user', user.id,
                         f'{user.username} → {status}')
        if _admin_commit('toggle admin'):
            flash(f'{user.username} → {status}', 'success')
        else:
            flash('Eroare la salvare.', 'danger')
    return _user_action_redirect(uid)

@admin.route('/user/<int:uid>/role', methods=['POST'])
@login_required
@admin_required
def set_user_role(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash('Nu iti poti schimba propriul rol!', 'danger')
        return redirect(url_for('admin.list_users'))
    user.set_role(request.form.get('role', 'user'))
    db.session.commit()
    flash(f'{user.username} -> {user.role_label}', 'success')
    return redirect(url_for('admin.list_users'))


@admin.route('/user/<int:uid>/toggle-ban', methods=['POST'])
@login_required
@role_required('moderator')
def toggle_ban(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash('Nu te poți bana singur!', 'danger')
    elif user.role_level >= current_user.role_level:
        flash('Nu poti bana un utilizator cu rol egal sau superior!', 'danger')
    else:
        # Check if attribute exists (in case migration failed), default to False
        if not hasattr(user, 'is_banned'):
            user.is_banned = False
            
        user.is_banned = not user.is_banned
        status = 'Banat' if user.is_banned else 'Debanat'
        log_admin_action('toggle_ban', 'user', user.id,
                         f'{user.username}: {status}')
        if _admin_commit('toggle ban'):
            flash(f'Utilizatorul {user.username} a fost {status}!', 'success')
        else:
            flash('Eroare la salvare.', 'danger')
    return _user_action_redirect(uid)

@admin.route('/user/<int:uid>/manage-gp', methods=['POST'])
@login_required
@admin_required
def manage_gp(uid):
    user = User.query.get_or_404(uid)
    try:
        amount = int(request.form.get('amount', 0))
    except ValueError:
        amount = 0
        
    if amount != 0:
        user.coins = (user.coins or 0) + amount
        # Optionally prevent negative balance
        if user.coins < 0:
            user.coins = 0

        action_word = "adăugat" if amount > 0 else "scăzut"
        log_admin_action('manage_gp', 'user', user.id,
                         f'{action_word} {abs(amount)} GP lui {user.username}')

        # Trimitem o notificare jucătorului
        from app.main.utils import create_notification
        create_notification(
            user.id,
            title='Modificare GP',
            message=f'Un administrator ți-a {action_word} {abs(amount)} GP.',
            type='system',
            action_url='#',
            commit=False
        )

        if _admin_commit('manage GP'):
            flash(f'GP actualizat cu succes pentru {user.username} ({"+" if amount > 0 else ""}{amount} GP).', 'success')
        else:
            flash('Eroare la salvare.', 'danger')
    else:
        flash('Te rugăm să introduci o sumă validă diferită de 0.', 'warning')

    return _user_action_redirect(uid)

@admin.route('/user/<int:uid>/change-password', methods=['POST'])
@login_required
@admin_required
def change_password(uid):
    user = User.query.get_or_404(uid)
    new_password = request.form.get('new_password', '').strip()
    
    if new_password and len(new_password) >= 6:
        user.set_password(new_password)
        log_admin_action('change_password', 'user', user.id,
                         f'Parolă schimbată pentru {user.username}')
        if _admin_commit('change password'):
            flash(f'Parola utilizatorului {user.username} a fost schimbată cu succes!', 'success')
        else:
            flash('Eroare la salvare.', 'danger')
    else:
        flash('Parola nouă trebuie să aibă minim 6 caractere!', 'danger')

    return _user_action_redirect(uid)
@admin.route('/tournaments')
@login_required
@admin_required
def list_tournaments():
    q = request.args.get('q', '').strip()
    try:
        page = int(request.args.get('page', 1))
    except (ValueError, TypeError):
        page = 1

    query = Tournament.query
    if q:
        query = query.filter(Tournament.name.ilike(f'%{q}%'))

    pagination = query.order_by(Tournament.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False)

    return render_template('admin/tournaments.html',
                           tournaments=pagination.items,
                           pagination=pagination, q=q)

@admin.route('/tournament/<int:tid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_tournament(tid):
    t = Tournament.query.get_or_404(tid)
    # Delete all related data to avoid FK violations
    from app.models import (
        TournamentChatMessage, TournamentMedia, TournamentStaff,
        BRMatchScore, BRMatch, MatchVote, MatchReport
    )
    # Delete MatchVotes for all matches of this tournament
    match_ids = [m.id for m in Match.query.filter_by(tournament_id=tid).all()]
    if match_ids:
        MatchVote.query.filter(MatchVote.match_id.in_(match_ids)).delete(synchronize_session=False)
        MatchReport.query.filter(MatchReport.match_id.in_(match_ids)).delete(synchronize_session=False)
    # Delete BR scores and matches
    br_match_ids = [m.id for m in BRMatch.query.filter_by(tournament_id=tid).all()]
    if br_match_ids:
        BRMatchScore.query.filter(BRMatchScore.match_id.in_(br_match_ids)).delete(synchronize_session=False)
    BRMatch.query.filter_by(tournament_id=tid).delete()
    # Delete regular matches
    Match.query.filter_by(tournament_id=tid).delete()
    # Delete participants
    TournamentParticipant.query.filter_by(tournament_id=tid).delete()
    # Delete chat, media, staff
    TournamentChatMessage.query.filter_by(tournament_id=tid).delete()
    TournamentMedia.query.filter_by(tournament_id=tid).delete()
    TournamentStaff.query.filter_by(tournament_id=tid).delete()
    db.session.delete(t)
    log_admin_action('delete_tournament', 'tournament', tid, f'Turneu șters: {t.name}')
    if not _admin_commit('delete tournament'):
        flash('Eroare la ștergere.', 'danger')
        return redirect(url_for('admin.list_tournaments'))
    flash('Turneul a fost sters.', 'success')
    return redirect(url_for('admin.list_tournaments'))


# Statusuri valide pentru turnee
TOURNAMENT_STATUSES = {
    'registration': 'Înscriere deschisă',
    'ongoing': 'În desfășurare',
    'finished': 'Finalizat',
    'cancelled': 'Anulat',
}


@admin.route('/tournament/<int:tid>/status', methods=['POST'])
@login_required
@admin_required
def change_tournament_status(tid):
    """Schimbă statusul unui turneu. La anulare, notifică participanții."""
    t = Tournament.query.get_or_404(tid)
    new_status = request.form.get('status', '').strip()

    if new_status not in TOURNAMENT_STATUSES:
        flash('Status invalid.', 'danger')
        return redirect(url_for('admin.manage_tournament', tid=tid))

    old_status = t.status
    t.status = new_status
    log_admin_action('change_tournament_status', 'tournament', t.id,
                     f'{t.name}: {old_status} → {new_status}')

    # La anulare, notificăm toți participanții
    if new_status == 'cancelled' and old_status != 'cancelled':
        from app.main.utils import create_notification
        participants = TournamentParticipant.query.filter_by(tournament_id=tid).all()
        notified_users = set()
        for p in participants:
            # Pentru echipe, notificăm membrii; pentru solo, userul
            if p.user_id:
                notified_users.add(p.user_id)
            elif p.team_id:
                from app.models import TeamMember
                for m in TeamMember.query.filter_by(team_id=p.team_id).all():
                    notified_users.add(m.user_id)
        for uid in notified_users:
            if uid:
                create_notification(
                    uid,
                    title='Turneu anulat',
                    message=f'Turneul „{t.name}" a fost anulat de organizatori.',
                    type='warning',
                    action_url=url_for('tournaments.detail', tid=t.id),
                    commit=False
                )

    if not _admin_commit('change tournament status'):
        flash('Eroare la schimbarea statusului.', 'danger')
        return redirect(url_for('admin.manage_tournament', tid=tid))

    flash(f'Status schimbat: {TOURNAMENT_STATUSES[new_status]}.', 'success')
    return redirect(url_for('admin.manage_tournament', tid=tid))


@admin.route('/tournament/<int:tid>/manage')
@login_required
@admin_required
def manage_tournament(tid):
    """Pagină de management complet pentru un turneu."""
    t = Tournament.query.get_or_404(tid)
    participants = TournamentParticipant.query.filter_by(tournament_id=tid).all()
    match_count = Match.query.filter_by(tournament_id=tid).count()
    return render_template('admin/manage_tournament.html',
                           tournament=t,
                           participants=participants,
                           match_count=match_count,
                           statuses=TOURNAMENT_STATUSES,
                           games=GAMES)


@admin.route('/tournament/<int:tid>/participant/<int:pid>/remove', methods=['POST'])
@login_required
@admin_required
def remove_participant(tid, pid):
    """Elimină un participant dintr-un turneu."""
    t = Tournament.query.get_or_404(tid)
    participant = TournamentParticipant.query.get_or_404(pid)

    if participant.tournament_id != tid:
        flash('Participantul nu aparține acestui turneu.', 'danger')
        return redirect(url_for('admin.manage_tournament', tid=tid))

    # Numele pentru log/notificare
    if participant.team_id:
        from app.models import Team
        entity = Team.query.get(participant.team_id)
        entity_name = entity.name if entity else f'Echipa #{participant.team_id}'
    else:
        entity = User.query.get(participant.user_id)
        entity_name = entity.username if entity else f'User #{participant.user_id}'

    db.session.delete(participant)
    log_admin_action('remove_participant', 'tournament', tid,
                     f'{entity_name} eliminat din {t.name}')

    # Notificăm
    from app.main.utils import create_notification
    if participant.user_id:
        create_notification(
            participant.user_id,
            title='Eliminat din turneu',
            message=f'Ai fost eliminat din turneul „{t.name}".',
            type='warning',
            action_url=url_for('tournaments.detail', tid=t.id),
            commit=False
        )

    if not _admin_commit('remove participant'):
        flash('Eroare la eliminare.', 'danger')
        return redirect(url_for('admin.manage_tournament', tid=tid))

    flash(f'{entity_name} a fost eliminat din turneu.', 'success')
    return redirect(url_for('admin.manage_tournament', tid=tid))


@admin.route('/team/<int:tid>/toggle-verify', methods=['POST'])
@login_required
@admin_required
def toggle_verify_team(tid):
    team = Team.query.get_or_404(tid)
    team.is_verified = not team.is_verified
    status = 'Verificată' if team.is_verified else 'Neverificată'
    log_admin_action('toggle_verify_team', 'team', team.id, f'{team.name}: {status}')
    _admin_commit('toggle verify team')
    flash(f'Echipa {team.name} a fost marcată ca {status}!', 'success')
    return redirect(request.referrer or url_for('admin.dashboard'))

@admin.route('/meci/<int:mid>/live', methods=['POST'])
@login_required
@admin_required
def set_live(mid):
    m = Match.query.get_or_404(mid)
    m.status = 'live'
    log_admin_action('set_live', 'match', m.id, f'Meci #{m.id} setat LIVE')
    _admin_commit('set live')
    flash('Meciul este acum LIVE!', 'success')
    return redirect(request.referrer or url_for('admin.list_tournaments'))

@admin.route('/reports')
@login_required
@role_required('moderator')
def list_reports():
    from app.models import MatchReport
    status_filter = request.args.get('status', 'pending')  # pending | resolved | dismissed | all

    query = MatchReport.query
    if status_filter != 'all':
        query = query.filter(MatchReport.status == status_filter)

    reports = query.order_by(MatchReport.created_at.desc()).all()

    # Contoare pentru tab-uri
    counts = {
        'pending':   MatchReport.query.filter_by(status='pending').count(),
        'resolved':  MatchReport.query.filter_by(status='resolved').count(),
        'dismissed': MatchReport.query.filter_by(status='dismissed').count(),
    }
    return render_template('admin/reports.html', reports=reports,
                           status_filter=status_filter, counts=counts)

@admin.route('/raport/<int:rid>/rezolva', methods=['POST'])
@login_required
@role_required('moderator')
def resolve_report(rid):
    from app.models import MatchReport
    report = MatchReport.query.get_or_404(rid)
    report.status = 'resolved'
    log_admin_action('resolve_report', 'report', report.id, f'Raport #{report.id} rezolvat')
    _admin_commit('resolve report')
    flash('Raportul a fost marcat ca rezolvat!', 'success')
    return redirect(url_for('admin.list_reports'))

@admin.route('/raport/<int:rid>/respinge', methods=['POST'])
@login_required
@admin_required
def dismiss_report(rid):
    from app.models import MatchReport
    report = MatchReport.query.get_or_404(rid)
    report.status = 'dismissed'
    log_admin_action('dismiss_report', 'report', report.id, f'Raport #{report.id} respins')
    _admin_commit('dismiss report')
    flash('Raportul a fost respins.', 'info')
    return redirect(url_for('admin.list_reports'))

@admin.route('/pagini')
@login_required
@admin_required
def list_pages():
    import os
    from flask import current_app
    template_dir = os.path.join(current_app.root_path, 'templates')
    files = []
    for root, dirs, filenames in os.walk(template_dir):
        for f in filenames:
            if f.endswith('.html'):
                rel_path = os.path.relpath(os.path.join(root, f), template_dir)
                rel_path = rel_path.replace('\\', '/')
                files.append(rel_path)
    files.sort()
    return render_template('admin/list_pages.html', files=files)

@admin.route('/pagini/edit/<path:filename>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_page(filename):
    import os
    from flask import current_app

    template_dir = os.path.realpath(os.path.join(current_app.root_path, 'templates'))
    file_path    = os.path.realpath(os.path.join(template_dir, filename))

    # Security: ensure resolved path is inside templates dir (prevents traversal on all OS)
    if not file_path.startswith(template_dir + os.sep) and file_path != template_dir:
        abort(400)

    if not os.path.exists(file_path):
        abort(404)


    if request.method == 'POST':
        content = request.form.get('content')
        import shutil
        try:
            shutil.copy(file_path, file_path + '.bak')
        except Exception as e:
            print(f"Eroare backup: {e}")
            
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        flash(f'Pagina {filename} a fost salvată! S-a creat o copie de rezervă (.bak).', 'success')
        return redirect(url_for('teams.org_detail', id=org_id))

# -----------------------------------------------------------------
# ADMIN TEAM MANAGEMENT
# -----------------------------------------------------------------
@admin.route('/teamuri', strict_slashes=False)
@login_required
@admin_required
def admin_teams():
    """List all teams for admin management."""
    teams = Team.query.order_by(Team.created_at.desc()).all()
    return render_template('admin/teams_list.html', teams=teams)

@admin.route('/teamuri/creeaza', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_create_team():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        tag = request.form.get('tag', '').strip()
        game = request.form.get('game', '').strip()
        description = request.form.get('description', '').strip()
        if not name or not tag or not game:
            flash('Nume, tag și joc sunt obligatorii.', 'danger')
            return redirect(url_for('admin.admin_create_team'))
        if Team.query.filter_by(name=name).first():
            flash('Există deja o echipă cu acest nume.', 'danger')
            return redirect(url_for('admin.admin_create_team'))
        team = Team(name=name, tag=tag, game=game, description=description,
                    owner_id=current_user.id)
        logo = request.files.get('logo')
        if logo and logo.filename:
            from app.teams.utils import save_picture
            team.logo_file = save_picture(logo)
        db.session.add(team)
        log_admin_action('create_team', 'team', None, f'Echipă creată: {team.name}')
        if not _admin_commit('admin create team'):
            flash('Eroare la creare.', 'danger')
            return redirect(url_for('admin.admin_teams'))
        flash(f'Echipa {team.name} a fost creată.', 'success')
        return redirect(url_for('admin.admin_teams'))
    return render_template('admin/teams_create.html', games=GAMES)

@admin.route('/teamuri/<int:tid>/editeaza', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_team(tid):
    team = Team.query.get_or_404(tid)
    if request.method == 'POST':
        team.name = request.form.get('name', team.name).strip()
        team.tag = request.form.get('tag', team.tag).strip()
        team.game = request.form.get('game', team.game).strip()
        team.description = request.form.get('description', team.description).strip()
        logo = request.files.get('logo')
        if logo and logo.filename:
            from app.teams.utils import save_picture
            team.logo_file = save_picture(logo)
        log_admin_action('edit_team', 'team', team.id, f'Echipă editată: {team.name}')
        if not _admin_commit('admin edit team'):
            flash('Eroare la salvare.', 'danger')
            return redirect(url_for('admin.admin_teams'))
        flash('Echipa a fost actualizată.', 'success')
        return redirect(url_for('admin.admin_teams'))
    return render_template('admin/teams_edit.html', team=team, games=GAMES)

@admin.route('/teamuri/<int:tid>/sterge', methods=['POST'])
@login_required
@admin_required
def admin_delete_team(tid):
    team = Team.query.get_or_404(tid)
    team_name = team.name
    db.session.delete(team)
    log_admin_action('delete_team', 'team', tid, f'Echipă ștearsă: {team_name}')
    if not _admin_commit('admin delete team'):
        flash('Eroare la ștergere.', 'danger')
        return redirect(url_for('admin.admin_teams'))
    flash('Echipa a fost ștearsă.', 'success')
    return redirect(url_for('admin.admin_teams'))
        
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    return render_template('admin/edit_page.html', filename=filename, content=content)

@admin.route('/sponsors', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_sponsors():
    import json
    import os
    from flask import current_app
    sponsors_path = os.path.join(current_app.root_path, 'sponsors.json')
    
    if request.method == 'POST':
        names = request.form.getlist('name[]')
        urls = request.form.getlist('url[]')
        icons = request.form.getlist('icon[]')
        old_logos = request.form.getlist('old_logo[]')
        
        sponsors = []
        for i in range(len(names)):
            if names[i].strip():
                logo_filename = old_logos[i] if i < len(old_logos) else ""
                file_key = f'logo_{i}'
                logo_file = request.files.get(file_key)
                if logo_file and logo_file.filename:
                    from app.tournaments.utils import save_tournament_file
                    logo_filename = save_tournament_file(logo_file, folder='sponsors', size=(400, 200))
                
                sponsors.append({
                    'name': names[i].strip(),
                    'url': urls[i].strip(),
                    'icon': icons[i].strip(),
                    'logo': logo_filename
                })
                
        with open(sponsors_path, 'w', encoding='utf-8') as f:
            json.dump(sponsors, f, indent=2, ensure_ascii=False)
            
        flash('Sponsorii au fost salvați!', 'success')
        return redirect(url_for('admin.dashboard'))
        
    sponsors = []
    if os.path.exists(sponsors_path):
        with open(sponsors_path, 'r', encoding='utf-8') as f:
            sponsors = json.load(f)
            
    return render_template('admin/edit_sponsors.html', sponsors=sponsors)

@admin.route('/anunt', methods=['GET', 'POST'])
@login_required
@role_required('moderator')
def edit_announcement():
    import json
    import os
    from flask import current_app
    announcement_path = os.path.join(current_app.root_path, 'announcement.json')
    
    if request.method == 'POST':
        text = request.form.get('text', '').strip()
        
        with open(announcement_path, 'w', encoding='utf-8') as f:
            json.dump({'text': text}, f, indent=2, ensure_ascii=False)
            
        flash('Anunțul a fost salvat!', 'success')
        return redirect(url_for('admin.dashboard'))
        
    announcement = ""
    if os.path.exists(announcement_path):
        with open(announcement_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                announcement = data.get('text', '')
            except (json.JSONDecodeError, OSError):
                pass
                
    return render_template('admin/edit_announcement.html', announcement=announcement)

@admin.route('/banere_jocuri', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_game_banners():
    import os
    from flask import current_app
    from PIL import Image
    
    # Same game list as the main app (main/routes.py GAMES)
    GAMES = {
        'cs2':            {'name': 'Counter-Strike 2',    'icon': 'fa-crosshairs'},
        'valorant':       {'name': 'Valorant',            'icon': 'fa-bolt'},
        'dota2':          {'name': 'Dota 2',              'icon': 'fa-shield-halved'},
        'fc26':           {'name': 'EA FC 26',            'icon': 'fa-futbol'},
        'pubg':           {'name': 'PUBG',                'icon': 'fa-gun'},
        'lol':            {'name': 'League of Legends',   'icon': 'fa-dragon'},
        'apex':           {'name': 'Apex Legends',        'icon': 'fa-person-running'},
        'fortnite':       {'name': 'Fortnite',            'icon': 'fa-fort-awesome'},
        'efootball':      {'name': 'eFootball',           'icon': 'fa-futbol'},
        'efootball_mobile': {'name': 'eFootball Mobile', 'icon': 'fa-mobile-screen'},
        'pubg_mobile':    {'name': 'PUBG Mobile',         'icon': 'fa-mobile-screen'},
        'clash_royale':   {'name': 'Clash Royale',        'icon': 'fa-crown'},
        'rocket_league':  {'name': 'Rocket League',       'icon': 'fa-car'},
        'brawl_stars':    {'name': 'Brawl Stars',         'icon': 'fa-star'},
    }
    
    if request.method == 'POST':
        games_dir = os.path.join(current_app.root_path, 'static', 'games')
        os.makedirs(games_dir, exist_ok=True)
        
        for slug in GAMES.keys():
            file_key = f'banner_{slug}'
            banner_file = request.files.get(file_key)
            if banner_file and banner_file.filename:
                target_path = os.path.join(games_dir, f"{slug}.png")
                try:
                    img = Image.open(banner_file)
                    img = img.convert('RGB')
                    img.save(target_path, 'PNG')
                except Exception as e:
                    print(f"Error saving banner for {slug}: {e}")
                    
        flash('Banerele au fost salvate cu succes!', 'success')
        return redirect(url_for('admin.edit_game_banners'))
        
    return render_template('admin/edit_game_banners.html', games=GAMES)

@admin.route('/refresh')
@login_required
@admin_required
def refresh():
    """Simple refresh route that redirects to the admin dashboard."""
    return redirect(url_for('admin.dashboard'))


