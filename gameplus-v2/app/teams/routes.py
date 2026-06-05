from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.teams import teams
from app.models import Team, TeamMember, User, Organization, OrganizationMember
from app import db
from datetime import datetime
from app.teams.utils import save_picture, save_sponsor_banner, save_org_file
from app.games_config import GAMES
import logging

logger = logging.getLogger(__name__)


def _team_commit(context='operațiune'):
    """Commit cu try/except + rollback + logging. Returnează True/False."""
    try:
        db.session.commit()
        return True
    except Exception as exc:
        db.session.rollback()
        logger.error('DB commit eșuat [%s]: %s', context, exc, exc_info=True)
        return False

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


@teams.route('/')
def list_teams():
    all_teams = Team.query.order_by(Team.created_at.desc()).all()
    return render_template('teams/list.html', teams=all_teams)

@teams.route('/creeaza', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        tag = request.form.get('tag', '').strip()
        game = request.form.get('game', '').strip()
        description = request.form.get('description', '').strip()

        if not name or not tag or not game:
            flash('Numele, tag-ul și jocul sunt obligatorii.', 'danger')
            return redirect(url_for('teams.create'))

        # Validăm că jocul e unul cunoscut
        if game not in GAMES:
            flash('Jocul selectat nu este valid.', 'danger')
            return redirect(url_for('teams.create'))

        if Team.query.filter_by(name=name).first():
            flash('Există deja o echipă cu acest nume!', 'danger')
            return redirect(url_for('teams.create'))

        team = Team(name=name, tag=tag, game=game, description=description, owner_id=current_user.id)
        db.session.add(team)
        # Adăugăm liderul ca membru automat (în aceeași tranzacție)
        db.session.flush()
        member = TeamMember(team_id=team.id, user_id=current_user.id, role='leader')
        db.session.add(member)

        if not _team_commit('creare echipa'):
            flash('Eroare la crearea echipei. Încearcă din nou.', 'danger')
            return redirect(url_for('teams.create'))

        flash(f'Echipa {team.name} a fost creată cu succes!', 'success')
        return redirect(url_for('teams.detail', id=team.id))

    return render_template('teams/create.html', games=GAMES)

@teams.route('/<int:id>')
def detail(id):
    team = Team.query.get_or_404(id)
    return render_template('teams/detail.html', team=team, countries=COUNTRIES)

@teams.route('/<int:id>/aplica', methods=['POST'])
@login_required
def apply(id):
    team = Team.query.get_or_404(id)
    
    # Verificăm dacă e deja în echipă
    if TeamMember.query.filter_by(team_id=team.id, user_id=current_user.id).first():
        flash('Ești deja în această echipă!', 'warning')
        return redirect(url_for('teams.detail', id=team.id))
        
    # Verificăm dacă există deja o cerere în așteptare
    from app.models import TeamInvite
    existing_request = TeamInvite.query.filter_by(team_id=team.id, user_id=current_user.id, status='pending', type='request').first()
    if existing_request:
        flash('Ai trimis deja o cerere de înscriere pentru această echipă.', 'warning')
        return redirect(url_for('teams.detail', id=team.id))
        
    # Creăm cererea
    request_invite = TeamInvite(team_id=team.id, user_id=current_user.id, type='request')
    db.session.add(request_invite)
    db.session.commit()
    
    from app.main.utils import create_notification
    create_notification(
        team.owner_id,
        'Cerere noua in echipa',
        f'{current_user.username} a aplicat la echipa ta {team.name}.',
        type='team',
        action_url=url_for('teams.detail', id=team.id)
    )
    
    flash('Cererea ta de înscriere a fost trimisă echipei!', 'success')
    return redirect(url_for('teams.detail', id=team.id))

@teams.route('/<int:id>/invita-membru', methods=['POST'])
@login_required
def invite_member(id):
    team = Team.query.get_or_404(id)
    
    if team.owner_id != current_user.id:
        flash('Doar liderul echipei poate invita membri!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    username = request.form.get('username', '').strip()
    user = User.query.filter_by(username=username).first()
    
    if not user:
        flash('Utilizatorul nu a fost găsit! Verifică numele și încearcă din nou.', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    # Verificăm dacă e deja în echipă
    if TeamMember.query.filter_by(team_id=team.id, user_id=user.id).first():
        flash('Utilizatorul este deja în echipă!', 'warning')
        return redirect(url_for('teams.detail', id=team.id))
        
    # Verificăm dacă există deja o invitație în așteptare
    from app.models import TeamInvite
    existing_invite = TeamInvite.query.filter_by(team_id=team.id, user_id=user.id, status='pending').first()
    if existing_invite:
        flash('A fost trimisă deja o invitație acestui utilizator.', 'warning')
        return redirect(url_for('teams.detail', id=team.id))

    # Verificăm că mai e loc în roster înainte de a invita
    if not team.can_add_starter() and not team.can_add_sub():
        flash(f'Roster complet ({team.MAX_STARTERS} titulari + {team.MAX_SUBS} rezerve). Nu mai poți invita.', 'danger')
        return redirect(url_for('teams.detail', id=team.id))

    invite = TeamInvite(team_id=team.id, user_id=user.id)
    db.session.add(invite)
    if not _team_commit('invitare membru'):
        flash('Eroare la trimiterea invitației. Încearcă din nou.', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
    
    from app.main.utils import create_notification
    create_notification(user.id, 'Invitatie in echipa', f'Ai fost invitat in echipa {team.name}.', type='team', action_url=url_for('teams.detail', id=team.id))
    
    flash(f'Invitația a fost trimisă către {user.username}!', 'success')
    return redirect(url_for('teams.detail', id=team.id))

@teams.route('/invitatie/<int:invite_id>/<action>', methods=['POST'])
@login_required
def respond_invite(invite_id, action):
    from app.models import TeamInvite, TeamMember
    invite = TeamInvite.query.get_or_404(invite_id)
    
    if invite.type == 'request':
        # Doar liderul echipei poate răspunde la cereri
        if invite.team.owner_id != current_user.id:
            flash('Doar liderul echipei poate răspunde la cereri!', 'danger')
            return redirect(url_for('teams.detail', id=invite.team.id))
    else:
        # Pentru invitații, doar utilizatorul invitat poate răspunde
        if invite.user_id != current_user.id:
            flash('Nu ai permisiunea de a răspunde la această invitație.', 'danger')
            return redirect(url_for('main.profile', username=current_user.username))
        
    if action == 'accept':
        # Verificăm dacă mai e loc în roster (4 titulari + 2 rezerve)
        team = invite.team
        if not TeamMember.query.filter_by(team_id=invite.team_id, user_id=invite.user_id).first():
            if team.can_add_starter():
                new_member_role = 'player'
            elif team.can_add_sub():
                new_member_role = 'sub'
            else:
                flash(f'Echipa {team.name} are roster-ul complet ({team.MAX_STARTERS} titulari + {team.MAX_SUBS} rezerve).', 'danger')
                return redirect(url_for('teams.detail', id=team.id) if invite.type == 'request'
                                else url_for('main.profile', username=current_user.username))
            invite.status = 'accepted'
            member = TeamMember(team_id=invite.team_id, user_id=invite.user_id, role=new_member_role)
            db.session.add(member)
        else:
            invite.status = 'accepted'

        if invite.type == 'request':
            flash(f'Ai acceptat cererea lui {invite.user.username} de a intra în echipă!', 'success')
        else:
            flash(f'Ai intrat în echipa {invite.team.name}!', 'success')
            
    elif action == 'reject':
        invite.status = 'rejected'
        if invite.type == 'request':
            flash(f'Ai respins cererea lui {invite.user.username}.', 'info')
        else:
            flash('Ai respins invitația.', 'info')
            
    db.session.commit()
    
    if invite.type == 'request':
        return redirect(url_for('teams.detail', id=invite.team.id))
    return redirect(url_for('main.profile', username=current_user.username))

@teams.route('/<int:team_id>/elimina-membru/<int:user_id>', methods=['POST'])
@login_required
def remove_member(team_id, user_id):
    team = Team.query.get_or_404(team_id)
    
    # Doar liderul sau membrul însuși poate da "leave"
    if team.owner_id != current_user.id and current_user.id != user_id:
        flash('Nu ai permisiunea de a elimina acest membru!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    if team.owner_id == user_id:
        flash('Nu poți elimina liderul echipei!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    member = TeamMember.query.filter_by(team_id=team.id, user_id=user_id).first()
    if member:
        db.session.delete(member)
        db.session.commit()
        flash('Membrul a fost eliminat din echipă.', 'info')
        
    return redirect(url_for('teams.detail', id=team.id))

@teams.route('/<int:id>/editeaza', methods=['GET', 'POST'])
@login_required
def edit(id):
    team = Team.query.get_or_404(id)
    if team.owner_id != current_user.id and not current_user.is_admin:
        flash('Doar liderul echipei sau un administrator poate edita detaliile!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    if request.method == 'POST':
        team.description = request.form.get('description', '').strip()
        team.social_discord = request.form.get('discord', '').strip()
        team.social_twitter = request.form.get('twitter', '').strip()
        team.social_instagram = request.form.get('instagram', '').strip()
        team.country = request.form.get('country', 'MD').strip()
        platform_list = request.form.getlist('platform_list')
        team.platforms = ', '.join(platform_list)
        
        logo = request.files.get('logo')
        if logo and logo.filename:
            logo_fn = save_picture(logo)
            team.logo_file = logo_fn
            
        sponsor1 = request.files.get('sponsor1')
        if sponsor1 and sponsor1.filename:
            sponsor1_fn = save_sponsor_banner(sponsor1)
            team.sponsor1_file = sponsor1_fn
            
        sponsor2 = request.files.get('sponsor2')
        if sponsor2 and sponsor2.filename:
            sponsor2_fn = save_sponsor_banner(sponsor2)
            team.sponsor2_file = sponsor2_fn
            
        db.session.commit()
        flash('Detaliile echipei au fost actualizate!', 'success')
        return redirect(url_for('teams.detail', id=team.id))
        
    return render_template('teams/edit.html', team=team, countries=COUNTRIES)

@teams.route('/<int:team_id>/schimba-rol/<int:user_id>', methods=['POST'])
@login_required
def change_role(team_id, user_id):
    team = Team.query.get_or_404(team_id)
    
    if team.owner_id != current_user.id:
        flash('Doar liderul echipei poate schimba rolurile!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    member = TeamMember.query.filter_by(team_id=team.id, user_id=user_id).first()
    if not member:
        flash('Utilizatorul nu este în echipă!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))
        
    new_role = request.form.get('role')
    valid_roles = ['captain', 'player', 'sub', 'coach']
    if new_role not in valid_roles:
        flash('Rol invalid!', 'danger')
        return redirect(url_for('teams.detail', id=team.id))

    # Verificare limite roster 4+2 la promovarea spre titular/rezervă.
    old_role = member.role
    starter_roles = ('leader', 'captain', 'player')
    if new_role in ('captain', 'player') and old_role not in starter_roles:
        if not team.can_add_starter():
            flash(f'Echipa are deja {team.MAX_STARTERS} titulari. Mută un titular pe rezervă mai întâi.', 'danger')
            return redirect(url_for('teams.detail', id=team.id))
    if new_role == 'sub' and old_role != 'sub':
        if not team.can_add_sub():
            flash(f'Echipa are deja {team.MAX_SUBS} rezerve.', 'danger')
            return redirect(url_for('teams.detail', id=team.id))

    member.role = new_role
    if not _team_commit('schimbare rol membru'):
        flash('Eroare la schimbarea rolului. Încearcă din nou.', 'danger')
        return redirect(url_for('teams.detail', id=team.id))

    role_labels = {'captain': 'Căpitan', 'player': 'Jucător', 'sub': 'Rezervă', 'coach': 'Coach'}
    flash(f'Rolul lui {member.user.username} a fost schimbat în {role_labels.get(new_role, new_role)}!', 'success')
    return redirect(url_for('teams.detail', id=team.id))

# ─── ORGANIZATIONS ────────────────────────────────────────

@teams.route('/organizatii')
def list_orgs():
    orgs = Organization.query.order_by(Organization.created_at.desc()).all()
    return render_template('orgs/list.html', orgs=orgs)

@teams.route('/organizatie/creeaza', methods=['GET', 'POST'])
@login_required
def create_org():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        if not name:
            flash('Numele organizației este obligatoriu!', 'danger')
            return redirect(url_for('teams.create_org'))
            
        existing_org = Organization.query.filter_by(name=name).first()
        if existing_org:
            flash('O organizație cu acest nume există deja!', 'danger')
            return redirect(url_for('teams.create_org'))
            
        org = Organization(name=name, description=description, owner_id=current_user.id)
        db.session.add(org)
        db.session.commit()
        
        flash('Organizația a fost creată cu succes!', 'success')
        return redirect(url_for('teams.list_orgs'))
        
    return render_template('orgs/create.html')

@teams.route('/organizatie/<int:id>')
def org_detail(id):
    org = Organization.query.get_or_404(id)
    my_teams = []
    if current_user.is_authenticated:
        my_teams = Team.query.filter_by(owner_id=current_user.id, organization_id=None).all()
    return render_template('orgs/detail.html', org=org, my_teams=my_teams)

@teams.route('/organizatie/<int:id>/adauga_echipa', methods=['POST'])
@login_required
def org_add_team(id):
    org = Organization.query.get_or_404(id)
    if org.owner_id != current_user.id and not current_user.is_admin:
        abort(403)
        
    team_id = request.form.get('team_id')
    if not team_id:
        flash('Selectează o echipă!', 'danger')
        return redirect(url_for('teams.org_detail', id=id))
        
    team = Team.query.get_or_404(team_id)
    if team.owner_id != current_user.id and not current_user.is_admin:
        abort(403)
        
    team.organization_id = id
    db.session.commit()
    
    flash(f'Echipa {team.name} a fost adăugată în organizație!', 'success')
    return redirect(url_for('teams.org_detail', id=id))

@teams.route('/organizatie/<int:id>/editeaza', methods=['GET', 'POST'])
@login_required
def edit_org(id):
    org = Organization.query.get_or_404(id)
    if org.owner_id != current_user.id and not current_user.is_admin:
        abort(403)
        
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        if not name:
            flash('Numele organizației este obligatoriu!', 'danger')
            return redirect(url_for('teams.edit_org', id=id))
            
        existing_org = Organization.query.filter_by(name=name).first()
        if existing_org and existing_org.id != id:
            flash('O organizație cu acest nume există deja!', 'danger')
            return redirect(url_for('teams.edit_org', id=id))
            
        org.name = name
        org.description = description
        org.social_discord = request.form.get('discord')
        org.social_instagram = request.form.get('instagram')
        org.social_youtube = request.form.get('youtube')
        org.social_tiktok = request.form.get('tiktok')
        
        if 'logo' in request.files:
            file = request.files['logo']
            if file and file.filename != '':
                org.logo_file = save_org_file(file, output_size=(250, 250))
                
        if 'banner' in request.files:
            file = request.files['banner']
            if file and file.filename != '':
                org.banner_file = save_org_file(file, output_size=(1200, 400))
                
        db.session.commit()
        flash('Organizația a fost actualizată!', 'success')
        return redirect(url_for('teams.org_detail', id=id))
        
@teams.route('/organizatie/<int:id>/adauga_membru', methods=['POST'])
@login_required
def org_add_member(id):
    org = Organization.query.get_or_404(id)
    if org.owner_id != current_user.id and not current_user.is_admin:
        abort(403)
        
    username = request.form.get('username')
    role = request.form.get('role')
    
    if not username or not role:
        flash('Completează toate câmpurile!', 'danger')
        return redirect(url_for('teams.org_detail', id=id))
        
    user = User.query.filter_by(username=username).first()
    if not user:
        flash('Utilizatorul nu a fost găsit!', 'danger')
        return redirect(url_for('teams.org_detail', id=id))
        
    existing_member = OrganizationMember.query.filter_by(organization_id=id, user_id=user.id).first()
    if existing_member:
        flash('Acest utilizator este deja membru în staff!', 'warning')
        return redirect(url_for('teams.org_detail', id=id))
        
    member = OrganizationMember(organization_id=id, user_id=user.id, role=role)
    db.session.add(member)
    db.session.commit()
    
    flash(f'{username} a fost adăugat în staff ca {role}!', 'success')
    return redirect(url_for('teams.org_detail', id=id))

@teams.route('/organizatie/<int:org_id>/elimina_membru/<int:member_id>', methods=['POST'])
@login_required
def org_remove_member(org_id, member_id):
    org = Organization.query.get_or_404(org_id)
    if org.owner_id != current_user.id and not current_user.is_admin:
        abort(403)
        
    member = OrganizationMember.query.get_or_404(member_id)
    if member.organization_id != org_id:
        abort(400)
        
    db.session.delete(member)
    db.session.commit()
    
    flash('Membrul a fost eliminat din staff!', 'success')
    return redirect(url_for('teams.org_detail', id=org_id))
