from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.scrims import scrims
from app.models import Scrim, Team
from app import db
from app.games_config import GAMES
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def _scrim_commit(context='operațiune scrim'):
    """Commit protejat: la eroare face rollback + log, returnează True/False."""
    try:
        db.session.commit()
        return True
    except Exception as exc:
        db.session.rollback()
        logger.error('Scrim commit eșuat [%s]: %s', context, exc, exc_info=True)
        return False


@scrims.route('/')
def index():
    # Filtre (din query string)
    game_filter = request.args.get('game', '').strip()
    rank_filter = request.args.get('rank', '').strip()

    query = Scrim.query.filter_by(status='open')
    if game_filter:
        query = query.filter(Scrim.game == game_filter)
    if rank_filter:
        query = query.filter(Scrim.rank_level == rank_filter)
    active_scrims = query.order_by(Scrim.created_at.desc()).all()

    # Scrims-urile mele (postate sau acceptate de echipele mele) — doar dacă e logat
    my_scrims = []
    my_team_ids = []
    if current_user.is_authenticated:
        my_team_ids = [t.id for t in current_user.teams_owned.all()]
        if my_team_ids:
            my_scrims = Scrim.query.filter(
                db.or_(
                    Scrim.team_id.in_(my_team_ids),
                    Scrim.accepted_by_team_id.in_(my_team_ids)
                )
            ).filter(Scrim.status.in_(['open', 'accepted'])).order_by(
                Scrim.created_at.desc()).all()

    # Lista de niveluri distincte (pentru dropdown-ul de filtrare)
    rank_levels = [r[0] for r in db.session.query(Scrim.rank_level)
                   .filter(Scrim.status == 'open').distinct().all() if r[0]]

    return render_template('scrims/index.html',
                           scrims=active_scrims,
                           my_scrims=my_scrims,
                           my_team_ids=my_team_ids,
                           games=GAMES,
                           rank_levels=rank_levels,
                           game_filter=game_filter,
                           rank_filter=rank_filter)


@scrims.route('/adauga', methods=['POST'])
@login_required
def create():
    team_id = request.form.get('team_id')
    game = request.form.get('game')
    rank_level = request.form.get('rank_level', '').strip() or 'Orice nivel'
    scheduled_raw = request.form.get('time_scheduled', '').strip()

    if not team_id or not game:
        flash('Selectează echipa și jocul pentru a posta un scrim!', 'danger')
        return redirect(url_for('scrims.index'))

    team = Team.query.get(team_id)
    if not team or (team.owner_id != current_user.id and not current_user.is_admin):
        flash('Nu poți posta un scrim pentru această echipă!', 'danger')
        return redirect(url_for('scrims.index'))

    # Parsăm data/ora programată (opțională), format din <input type="datetime-local">
    time_scheduled = None
    if scheduled_raw:
        try:
            time_scheduled = datetime.fromisoformat(scheduled_raw)
        except ValueError:
            flash('Data programată nu este validă.', 'warning')
            return redirect(url_for('scrims.index'))

    scrim = Scrim(team_id=team.id, game=game, rank_level=rank_level,
                  time_scheduled=time_scheduled)
    db.session.add(scrim)
    if not _scrim_commit('creare scrim'):
        flash('Eroare la postarea anunțului. Încearcă din nou.', 'danger')
        return redirect(url_for('scrims.index'))

    flash('Anunțul pentru Scrim a fost postat!', 'success')
    return redirect(url_for('scrims.index'))


@scrims.route('/<int:id>/accepta', methods=['POST'])
@login_required
def accept(id):
    scrim = Scrim.query.get_or_404(id)
    my_team_id = request.form.get('my_team_id')

    if not my_team_id:
        flash('Trebuie să selectezi cu ce echipă joci!', 'danger')
        return redirect(url_for('scrims.index'))

    my_team = Team.query.get(my_team_id)
    if not my_team or my_team.owner_id != current_user.id:
        flash('Acțiune nepermisă.', 'danger')
        return redirect(url_for('scrims.index'))

    if my_team.id == scrim.team_id:
        flash('Nu poți accepta propriul scrim!', 'warning')
        return redirect(url_for('scrims.index'))

    if scrim.status != 'open':
        flash('Acest scrim nu mai este disponibil.', 'warning')
        return redirect(url_for('scrims.index'))

    scrim.status = 'accepted'
    scrim.accepted_by_team_id = my_team.id

    from app.main.utils import create_notification
    create_notification(
        scrim.team.owner_id,
        'Scrim acceptat',
        f'Echipa {my_team.name} a acceptat provocarea la Scrim.',
        type='scrim',
        action_url=url_for('scrims.index'),
        commit=False
    )

    if not _scrim_commit('acceptare scrim'):
        flash('Eroare la acceptarea scrim-ului. Încearcă din nou.', 'danger')
        return redirect(url_for('scrims.index'))

    flash(f'Ai acceptat scrim-ul! Acum poți discuta cu echipa {scrim.team.name}.', 'success')
    return redirect(url_for('scrims.index'))


@scrims.route('/<int:id>/anuleaza', methods=['POST'])
@login_required
def cancel(id):
    """Anulează un scrim postat de o echipă a userului (sau de admin)."""
    scrim = Scrim.query.get_or_404(id)

    # Doar proprietarul echipei care a postat (sau admin) poate anula
    poster_owner_id = scrim.team.owner_id if scrim.team else None
    if poster_owner_id != current_user.id and not current_user.is_admin:
        flash('Nu poți anula acest scrim.', 'danger')
        return redirect(url_for('scrims.index'))

    scrim.status = 'cancelled'

    # Dacă fusese acceptat, notificăm echipa care acceptase
    if scrim.accepted_by_team_id and scrim.accepted_team:
        from app.main.utils import create_notification
        create_notification(
            scrim.accepted_team.owner_id,
            'Scrim anulat',
            f'Scrim-ul cu echipa {scrim.team.name} a fost anulat.',
            type='scrim',
            action_url=url_for('scrims.index'),
            commit=False
        )

    if not _scrim_commit('anulare scrim'):
        flash('Eroare la anulare. Încearcă din nou.', 'danger')
        return redirect(url_for('scrims.index'))

    flash('Scrim-ul a fost anulat.', 'success')
    return redirect(url_for('scrims.index'))
