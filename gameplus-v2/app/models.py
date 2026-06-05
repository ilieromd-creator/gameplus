from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc)
import math
import random
from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class BaseModel(db.Model):
    __abstract__ = True
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

# ─── USERS ────────────────────────────────────────────────
class User(UserMixin, BaseModel):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    first_name    = db.Column(db.String(100), default='')
    last_name     = db.Column(db.String(100), default='')
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin      = db.Column(db.Boolean, default=False)
    is_banned     = db.Column(db.Boolean, default=False)

    role          = db.Column(db.String(20), default='user', nullable=False)  # user < creator < moderator < admin

    ROLE_LEVELS = {'user': 0, 'creator': 1, 'moderator': 2, 'admin': 3}
    ROLE_LABELS = {'user': 'Utilizator', 'creator': 'Creator turnee',
                   'moderator': 'Moderator', 'admin': 'Administrator'}

    @property
    def role_level(self):
        lvl = self.ROLE_LEVELS.get(self.role or 'user', 0)
        if self.is_admin:
            lvl = max(lvl, self.ROLE_LEVELS['admin'])
        return lvl

    @property
    def is_moderator(self):
        return self.role_level >= self.ROLE_LEVELS['moderator']

    @property
    def can_create_tournament(self):
        return self.role_level >= self.ROLE_LEVELS['creator']

    @property
    def role_label(self):
        if self.is_admin and (self.role or 'user') != 'admin':
            return self.ROLE_LABELS['admin']
        return self.ROLE_LABELS.get(self.role or 'user', 'Utilizator')

    def set_role(self, new_role):
        if new_role not in self.ROLE_LEVELS:
            new_role = 'user'
        self.role = new_role
        self.is_admin = (new_role == 'admin')
    bio           = db.Column(db.Text, default='')
    favorite_game = db.Column(db.String(50), default='')
    console       = db.Column(db.String(50), default='')
    level         = db.Column(db.Integer, default=1)
    xp            = db.Column(db.Integer, default=0)
    avatar_file   = db.Column(db.String(100), default='default_user.png')
    banner_file   = db.Column(db.String(100), default='default_banner.png')
    country       = db.Column(db.String(2), default='MD')
    social_telegram = db.Column(db.String(150), default='')
    social_whatsapp = db.Column(db.String(150), default='')
    social_youtube  = db.Column(db.String(150), default='')
    social_tiktok   = db.Column(db.String(150), default='')
    social_instagram= db.Column(db.String(150), default='')
    social_facebook = db.Column(db.String(150), default='')
    social_discord  = db.Column(db.String(150), default='')
    social_steam    = db.Column(db.String(150), default='')
    discord_id      = db.Column(db.String(50), default='', index=True)
    created_at    = db.Column(db.DateTime, default=utc_now)
    last_login_reward_at = db.Column(db.DateTime, nullable=True)
    last_seen     = db.Column(db.DateTime, nullable=True)
    badges        = db.Column(db.String(500), default='') # Comma separated list of badge names
    wins          = db.Column(db.Integer, default=0)
    losses        = db.Column(db.Integer, default=0)
    trophies_count= db.Column(db.Integer, default=0)
    elo_rating         = db.Column(db.Integer, default=1000)
    current_win_streak = db.Column(db.Integer, default=0)
    highest_win_streak = db.Column(db.Integer, default=0)
    city               = db.Column(db.String(100), default='')
    
    # Shop fields
    coins              = db.Column(db.Integer, default=0)
    purchased_items    = db.Column(db.Text, default='[]')
    profile_color        = db.Column(db.String(50), nullable=True)
    profile_font         = db.Column(db.String(50), nullable=True)
    site_font            = db.Column(db.String(50), nullable=True)
    profile_animation    = db.Column(db.String(50), nullable=True)
    profile_frame        = db.Column(db.String(100), nullable=True)
    profile_banner_style = db.Column(db.String(50), nullable=True)
    banner_frame         = db.Column(db.String(100), nullable=True)
    message_theme        = db.Column(db.String(50), nullable=True)

    @property
    def card_stats(self):
        import random
        # Folosim ID-ul ca seed pentru ca statisticile să fie stabile (să nu se schimbe la fiecare refresh)
        rng = random.Random(self.id)
        
        # Calculăm OVR (Overall) bazat pe nivelul utilizatorului
        ovr = 60 + min(self.level * 2, 35) # Între 60 și 95
        
        pac = rng.randint(60, 99)
        sho = rng.randint(50, 95)
        pas = rng.randint(60, 95)
        dri = rng.randint(60, 99)
        _def = rng.randint(40, 90)
        phy = rng.randint(50, 95)
        
        # Ajustăm un pic în funcție de nivel
        if self.level > 10:
            pac = min(pac + 10, 99)
            sho = min(sho + 10, 99)
            
        return {
            'OVR': ovr,
            'PAC': pac,
            'SHO': sho,
            'PAS': pas,
            'DRI': dri,
            'DEF': _def,
            'PHY': phy
        }

    teams_owned  = db.relationship('Team', backref='owner', lazy='dynamic',
                                   foreign_keys='Team.owner_id')
    memberships  = db.relationship('TeamMember', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class Notification(BaseModel):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), default='info')
    action_url = db.Column(db.String(255), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utc_now)

    user = db.relationship('User', backref=db.backref('notifications', lazy='dynamic'))

    def __repr__(self):
        return f'<Notification {self.id} for User {self.user_id}>'

class Challenge(BaseModel):
    __tablename__ = 'challenges'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    game = db.Column(db.String(50), nullable=False)
    message = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), default='pending') # pending, accepted, rejected
    created_at = db.Column(db.DateTime, default=utc_now)
    
    sender = db.relationship('User', foreign_keys=[sender_id], backref='challenges_sent')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='challenges_received')

class Friendship(BaseModel):
    __tablename__ = 'friendships'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    friend_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    status = db.Column(db.String(20), index=True, default='pending') # pending, accepted
    created_at = db.Column(db.DateTime, index=True, default=utc_now)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'friend_id', name='_user_friend_uc'),)
    
    # Relații pentru a accesa ușor prietenii
    user = db.relationship('User', foreign_keys=[user_id], backref='sent_requests')
    friend = db.relationship('User', foreign_keys=[friend_id], backref='received_requests')

class TeamInvite(BaseModel):
    __tablename__ = 'team_invites'
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    status = db.Column(db.String(20), default='pending') # pending, accepted, rejected
    type = db.Column(db.String(20), default='invite') # invite, request
    created_at = db.Column(db.DateTime, default=utc_now)
    
    team = db.relationship('Team', backref='invites')
    user = db.relationship('User', backref='team_invites')

class DirectMessage(BaseModel):
    __tablename__ = 'direct_messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utc_now)
    
    sender = db.relationship('User', foreign_keys=[sender_id], backref='dms_sent')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='dms_received')

# ─── ORGANIZATIONS ────────────────────────────────────────
class Organization(BaseModel):
    __tablename__ = 'organizations'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, default='')
    owner_id    = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    logo_file   = db.Column(db.String(100), default='default_org.png')
    banner_file = db.Column(db.String(100), default='default_banner.png')
    social_discord   = db.Column(db.String(150), default='')
    social_instagram = db.Column(db.String(150), default='')
    social_twitter   = db.Column(db.String(150), default='')
    social_youtube   = db.Column(db.String(150), default='')
    social_facebook  = db.Column(db.String(150), default='')
    social_tiktok    = db.Column(db.String(150), default='')
    social_telegram  = db.Column(db.String(150), default='')
    created_at  = db.Column(db.DateTime, default=utc_now)

    owner       = db.relationship('User', backref='organizations_owned')
    teams       = db.relationship('Team', backref='organization', lazy='dynamic')
    members     = db.relationship('OrganizationMember', backref='organization', lazy='dynamic', cascade='all, delete-orphan')

class OrganizationMember(BaseModel):
    __tablename__ = 'organization_members'
    id          = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), index=True, nullable=False)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    role        = db.Column(db.String(50), default='member') # manager, coach, analyst, content_creator
    created_at  = db.Column(db.DateTime, default=utc_now)

    user        = db.relationship('User', backref='org_memberships')

# ─── TEAMS ────────────────────────────────────────────────
class Team(BaseModel):
    __tablename__ = 'teams'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)
    tag         = db.Column(db.String(10), nullable=False)
    game        = db.Column(db.String(50), nullable=False)
    description      = db.Column(db.Text, default='')
    owner_id         = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    organization_id  = db.Column(db.Integer, db.ForeignKey('organizations.id'), index=True, nullable=True)
    logo_file        = db.Column(db.String(100), default='default_team.png')
    social_discord   = db.Column(db.String(150), default='')
    social_twitter   = db.Column(db.String(150), default='')
    social_instagram = db.Column(db.String(150), default='')
    country          = db.Column(db.String(2), default='MD')
    platforms        = db.Column(db.String(100), default='')
    created_at       = db.Column(db.DateTime, default=utc_now)
    is_verified      = db.Column(db.Boolean, default=False)
    sponsor1_file    = db.Column(db.String(100), nullable=True)
    sponsor2_file    = db.Column(db.String(100), nullable=True)
    wins             = db.Column(db.Integer, default=0)
    losses           = db.Column(db.Integer, default=0)
    trophies_count   = db.Column(db.Integer, default=0)
    elo_rating         = db.Column(db.Integer, default=1000)
    current_win_streak = db.Column(db.Integer, default=0)
    highest_win_streak = db.Column(db.Integer, default=0)
    city               = db.Column(db.String(100), default='')

    members       = db.relationship('TeamMember', backref='team', lazy='dynamic', cascade='all, delete-orphan')
    participations = db.relationship('TournamentParticipant', backref='team', lazy='dynamic')

    @property
    def max_starters(self):
        """Numărul de titulari permis, în funcție de jocul echipei."""
        from app.games_config import get_roster_limits
        starters, _ = get_roster_limits(self.game)
        return starters

    @property
    def max_subs(self):
        """Numărul de rezerve permis, în funcție de jocul echipei."""
        from app.games_config import get_roster_limits
        _, subs = get_roster_limits(self.game)
        return subs

    # Aliasuri compatibile cu codul vechi (folosit în template-uri/rute)
    @property
    def MAX_STARTERS(self):
        return self.max_starters

    @property
    def MAX_SUBS(self):
        return self.max_subs

    def starters(self):
        """Membrii titulari (rol leader, captain sau player)."""
        return [m for m in self.members if m.role in ('leader', 'captain', 'player')]

    def subs(self):
        """Membrii rezervă."""
        return [m for m in self.members if m.role == 'sub']

    def staff(self):
        """Membri non-jucători (coach)."""
        return [m for m in self.members if m.role == 'coach']

    def starter_count(self):
        return len(self.starters())

    def sub_count(self):
        return len(self.subs())

    def can_add_starter(self):
        return self.starter_count() < self.max_starters

    def can_add_sub(self):
        return self.sub_count() < self.max_subs

    def has_full_lineup(self):
        """True dacă echipa are toți titularii necesari (necesar la înscriere în turneu)."""
        return self.starter_count() >= self.max_starters

    def __repr__(self):
        return f'<Team {self.name}>'

class TeamMember(BaseModel):
    __tablename__ = 'team_members'
    id        = db.Column(db.Integer, primary_key=True)
    team_id   = db.Column(db.Integer, db.ForeignKey('teams.id', ondelete='CASCADE'), index=True, nullable=False)
    user_id   = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    role      = db.Column(db.String(50), default='player')
    joined_at = db.Column(db.DateTime, index=True, default=utc_now)
    
    __table_args__ = (db.UniqueConstraint('team_id', 'user_id', name='_team_user_uc'),)

class RecruitmentPost(BaseModel):
    __tablename__ = 'recruitment_posts'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    team_id     = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True) # Null if player is LFG
    post_type   = db.Column(db.String(10), nullable=False) # 'LFG' or 'LFP'
    game        = db.Column(db.String(50), nullable=False)
    role        = db.Column(db.String(50))
    description = db.Column(db.Text)
    created_at  = db.Column(db.DateTime, default=utc_now)

    user = db.relationship('User', backref=db.backref('recruitment_posts', lazy='dynamic'))
    team = db.relationship('Team', backref=db.backref('recruitment_posts', lazy='dynamic'))

    def __repr__(self):
        return f'<RecruitmentPost {self.post_type} by {self.id}>'

class Scrim(BaseModel):
    __tablename__ = 'scrims'
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=False)
    game = db.Column(db.String(50), nullable=False)
    rank_level = db.Column(db.String(50), default='Orice nivel')
    time_scheduled = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='open') # open, accepted, cancelled, finished
    accepted_by_team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    
    team = db.relationship('Team', foreign_keys=[team_id], backref='scrims_posted')
    accepted_team = db.relationship('Team', foreign_keys=[accepted_by_team_id], backref='scrims_accepted')

# ─── TOURNAMENTS ───────────────────────────────────────────
class Tournament(BaseModel):
    __tablename__ = 'tournaments'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(150), nullable=False)
    game        = db.Column(db.String(50),  nullable=False)
    type        = db.Column(db.String(20),  default='team') # 'team' or 'solo'
    location_type = db.Column(db.String(20), default='online') # 'online' or 'offline'
    format      = db.Column(db.String(50),  default='single_elimination')
    best_of     = db.Column(db.Integer, default=1)
    max_teams   = db.Column(db.Integer, default=8)
    prize_pool  = db.Column(db.String(100), default='0')
    currency    = db.Column(db.String(10),  default='MDL')
    description = db.Column(db.Text, default='')
    rules       = db.Column(db.Text, default='')
    start_date  = db.Column(db.DateTime, nullable=True)
    status      = db.Column(db.String(20), default='registration')
    # registration | ongoing | finished | cancelled
    logo_file   = db.Column(db.String(100), default='default_tournament.png')
    bg_file     = db.Column(db.String(100), default='default_tournament_bg.jpg')
    sponsor1_file = db.Column(db.String(100), nullable=True)
    sponsor1_title = db.Column(db.String(50), default='Prezentat de')
    sponsor2_file = db.Column(db.String(100), nullable=True)
    sponsor2_title = db.Column(db.String(50), default='Partener')
    sponsor1_link = db.Column(db.String(255), nullable=True)
    sponsor2_link = db.Column(db.String(255), nullable=True)
    header_sponsor1_file = db.Column(db.String(100), nullable=True)
    header_sponsor1_title = db.Column(db.String(50), default='Prezentat de')
    header_sponsor1_link = db.Column(db.String(255), nullable=True)
    header_sponsor2_file = db.Column(db.String(100), nullable=True)
    header_sponsor2_title = db.Column(db.String(50), default='Partener')
    header_sponsor2_link = db.Column(db.String(255), nullable=True)
    region      = db.Column(db.String(50), default='Europe')
    platform    = db.Column(db.String(50), default='PC')
    map_pool    = db.Column(db.String(200), default='')
    perspective = db.Column(db.String(50), default='FPP')
    badge_name  = db.Column(db.String(100), default='')
    created_by  = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    created_at  = db.Column(db.DateTime, default=utc_now)
    winner_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    winner_team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)

    creator      = db.relationship('User', backref='tournaments_created', foreign_keys=[created_by])
    winner_user  = db.relationship('User', backref='tournaments_won', foreign_keys=[winner_user_id])
    winner_team  = db.relationship('Team', backref='tournaments_won', foreign_keys=[winner_team_id])
    participants = db.relationship('TournamentParticipant', backref='tournament', lazy='dynamic')
    matches      = db.relationship('Match', backref='tournament', lazy='dynamic')
    staff_members = db.relationship('TournamentStaff', backref='tournament', lazy=True)

    def participant_count(self):
        return self.participants.count()

    def is_full(self):
        return self.participant_count() >= self.max_teams

    
    def generate_br_groups(self):
        """Generates Group Stage matches for Battle Royale."""
        import random
        import string
        
        participants = self.participants.all()
        if not participants:
            return False
            
        p_list = list(participants)
        random.shuffle(p_list)
        
        # Lobby-uri de max 16 echipe (standard PUBG Mobile).
        # Cu peste 16 participanți, împărțim în mai multe lobby-uri (grupe).
        TEAMS_PER_LOBBY = 16
        num_groups = max(1, (len(p_list) + TEAMS_PER_LOBBY - 1) // TEAMS_PER_LOBBY)
        
        groups = [[] for _ in range(num_groups)]
        for i, p in enumerate(p_list):
            groups[i % num_groups].append(p)
            
        group_names = list(string.ascii_uppercase)[:num_groups]
        
        BRMatch.query.filter_by(tournament_id=self.id).delete()
        db.session.flush()
        
        # Save group assignments
        for g_idx, group in enumerate(groups):
            g_name = group_names[g_idx]
            for p in group:
                p.group_name = g_name
                
        # Numărul de meciuri per lobby vine din best_of (ales în formular).
        num_matches = self.best_of if self.best_of and self.best_of > 0 else 6
        
        # Generate matches for each group
        for g_idx, group in enumerate(groups):
            g_name = group_names[g_idx]
            for m_num in range(1, num_matches + 1):
                match = BRMatch(
                    tournament_id=self.id,
                    stage='group_stage',
                    group_name=g_name,
                    match_number=m_num,
                    status='pending'
                )
                db.session.add(match)
                db.session.flush() # to get match.id
                
                # Add scores entries
                for p in group:
                    score = BRMatchScore(
                        match_id=match.id,
                        team_id=p.team_id,
                        user_id=p.user_id
                    )
                    db.session.add(score)
                    
        self.status = 'ongoing'
        db.session.commit()
        return True

    def generate_groups(self):
        """Generates a group stage with groups of 4."""
        participants = self.participants.all()
        if len(participants) < 4:
            return False
            
        import random
        import string
        
        p_list = list(participants)
        random.shuffle(p_list)
        
        groups = [p_list[i:i+4] for i in range(0, len(p_list), 4)]
        group_names = list(string.ascii_uppercase)
        
        # Use Match from app.models inside to avoid circular imports if any, or just use it
        Match.query.filter_by(tournament_id=self.id).delete()
        db.session.flush()
        
        for g_idx, group in enumerate(groups):
            g_name = group_names[g_idx] if g_idx < len(group_names) else f"G{g_idx+1}"
            
            for p in group:
                p.group_name = g_name
                
            n = len(group)
            for i in range(n):
                for j in range(i+1, n):
                    p1 = group[i]
                    p2 = group[j]
                    
                    if self.type == 'solo':
                        m = Match(
                            tournament_id=self.id,
                            round=0,
                            match_number=0,
                            user1_id=p1.user_id,
                            user2_id=p2.user_id,
                            group_name=g_name,
                            status='pending'
                        )
                    else:
                        m = Match(
                            tournament_id=self.id,
                            round=0,
                            match_number=0,
                            team1_id=p1.team_id,
                            team2_id=p2.team_id,
                            group_name=g_name,
                            status='pending'
                        )
                    db.session.add(m)
                    
        self.status = 'ongoing'
        db.session.commit()
        return True

    def generate_knockout_stage(self):
        """Advances top 2 from each group to a single elimination bracket."""
        from app.models import Match, TournamentParticipant
        from collections import defaultdict
        import random
        
        # 1. Get all group matches
        matches = Match.query.filter_by(tournament_id=self.id, round=0).all()
        
        # 2. Calculate points
        points = defaultdict(int)
        for m in matches:
            if m.status == 'finished':
                if self.type == 'solo':
                    if m.score1 > m.score2: points[m.user1_id] += 3
                    elif m.score2 > m.score1: points[m.user2_id] += 3
                    else:
                        points[m.user1_id] += 1
                        points[m.user2_id] += 1
                else:
                    if m.score1 > m.score2: points[m.team1_id] += 3
                    elif m.score2 > m.score1: points[m.team2_id] += 3
                    else:
                        points[m.team1_id] += 1
                        points[m.team2_id] += 1
                        
        # 3. Group participants by group_name
        parts = TournamentParticipant.query.filter_by(tournament_id=self.id).all()
        groups = defaultdict(list)
        for p in parts:
            if p.group_name:
                groups[p.group_name].append(p)
                
        # 4. For each group, sort by points and take top 2
        qualified = []
        for g_name, g_parts in groups.items():
            if self.type == 'solo':
                g_parts.sort(key=lambda p: points[p.user_id], reverse=True)
            else:
                g_parts.sort(key=lambda p: points[p.team_id], reverse=True)
            qualified.extend(g_parts[:2])
            
        # 5. Generate Bracket with qualified participants
        random.shuffle(qualified)
        n = len(qualified)
        if n < 2:
            return False
            
        for i in range(0, n, 2):
            if i + 1 < n:
                p1 = qualified[i]
                p2 = qualified[i+1]
                
                if self.type == 'solo':
                    m = Match(
                        tournament_id=self.id,
                        round=1,
                        match_number=i//2,
                        user1_id=p1.user_id,
                        user2_id=p2.user_id,
                        status='pending'
                    )
                else:
                    m = Match(
                        tournament_id=self.id,
                        round=1,
                        match_number=i//2,
                        team1_id=p1.team_id,
                        team2_id=p2.team_id,
                        status='pending'
                    )
                db.session.add(m)
                
        db.session.commit()
        return True

    def generate_bracket(self):
        """Bracket generator.
        Supported: single_elimination, round_robin (real), double_elimination
        and swiss (SE fallback — neimplementate complet încă).
        battle_royale și groups_knockout folosesc generate_groups separat.
        """
        if self.format == 'groups_knockout':
            return self.generate_groups()

        if self.format == 'round_robin':
            return self.generate_round_robin()

        if self.type == 'solo':
            participants_list = [p.user for p in self.participants.all()]
        else:
            participants_list = [p.team for p in self.participants.all()]

        if len(participants_list) < 2:

            return False

        # Remove old matches
        Match.query.filter_by(tournament_id=self.id).delete()
        db.session.flush()

        random.shuffle(participants_list)
        pairs = [(participants_list[i], participants_list[i+1] if i+1 < len(participants_list) else None)
                 for i in range(0, len(participants_list), 2)]

        for idx, (p1, p2) in enumerate(pairs):
            if self.type == 'solo':
                m = Match(
                    tournament_id=self.id,
                    round=1,
                    match_number=idx + 1,
                    user1_id=p1.id,
                    user2_id=p2.id if p2 else None,
                    winner_user_id=p1.id if p2 is None else None,
                    status='bye' if p2 is None else 'pending'
                )
            else:
                m = Match(
                    tournament_id=self.id,
                    round=1,
                    match_number=idx + 1,
                    team1_id=p1.id,
                    team2_id=p2.id if p2 else None,
                    winner_id=p1.id if p2 is None else None,
                    status='bye' if p2 is None else 'pending'
                )
            db.session.add(m)

        self.status = 'ongoing'
        db.session.commit()
        return True

    def generate_round_robin(self):
        """
        Round robin: fiecare participant joacă cu fiecare exact o dată.
        Generează toate meciurile (C(n,2)) deodată, repartizate pe runde
        prin metoda cercului (fiecare rundă = un set de meciuri simultane).
        """
        if self.type == 'solo':
            participants_list = [p.user for p in self.participants.all()]
        else:
            participants_list = [p.team for p in self.participants.all()]

        if len(participants_list) < 2:
            return False

        Match.query.filter_by(tournament_id=self.id).delete()
        db.session.flush()

        random.shuffle(participants_list)
        players = list(participants_list)
        # Metoda cercului: cu nr. impar adăugăm un "bye" (None)
        if len(players) % 2 == 1:
            players.append(None)

        n = len(players)
        rounds = n - 1
        half = n // 2
        match_num = 1

        for r in range(rounds):
            for i in range(half):
                p1 = players[i]
                p2 = players[n - 1 - i]
                if p1 is None or p2 is None:
                    continue  # bye — nu generăm meci
                if self.type == 'solo':
                    m = Match(tournament_id=self.id, round=r + 1, match_number=match_num,
                              user1_id=p1.id, user2_id=p2.id, status='pending')
                else:
                    m = Match(tournament_id=self.id, round=r + 1, match_number=match_num,
                              team1_id=p1.id, team2_id=p2.id, status='pending')
                db.session.add(m)
                match_num += 1
            # Rotire (primul fix, restul se rotesc)
            players = [players[0]] + [players[-1]] + players[1:-1]

        self.status = 'ongoing'
        db.session.commit()
        return True

    def get_round_robin_standings(self):
        """
        Clasament pentru round robin: victorii, înfrângeri, meciuri jucate.
        Întoarce listă de dict-uri sortată după victorii.
        """
        matches = Match.query.filter_by(tournament_id=self.id).all()
        stats = {}  # entity_id -> {'entity', 'wins', 'losses', 'played'}

        def ensure(entity):
            if entity and entity.id not in stats:
                stats[entity.id] = {'entity': entity, 'wins': 0, 'losses': 0, 'played': 0}

        for m in matches:
            if self.type == 'solo':
                e1 = m.user1; e2 = m.user2; winner = m.winner_user_id
            else:
                e1 = m.team1; e2 = m.team2; winner = m.winner_id
            ensure(e1); ensure(e2)
            if m.status == 'finished' and winner:
                if e1 and e2:
                    stats[e1.id]['played'] += 1
                    stats[e2.id]['played'] += 1
                    if winner == e1.id:
                        stats[e1.id]['wins'] += 1
                        stats[e2.id]['losses'] += 1
                    elif winner == e2.id:
                        stats[e2.id]['wins'] += 1
                        stats[e1.id]['losses'] += 1

        standings = list(stats.values())
        standings.sort(key=lambda s: (s['wins'], -s['losses']), reverse=True)
        return standings

    def __repr__(self):
        return f'<Tournament {self.name}>'

    
    def get_br_standings(self):
        """Returns a list of dicts with team/user and their total BR points, kills, WWCDs"""
        standings = {}
        for match in self.br_matches:
            for score in match.scores:
                key = score.team_id if self.type != 'solo' else score.user_id
                if not key: continue
                if key not in standings:
                    standings[key] = {
                        'team': score.team,
                        'user': score.user,
                        'matches_played': 0,
                        'kills': 0,
                        'placement_points': 0,
                        'total_points': 0,
                        'wwcd': 0
                    }
                
                s = standings[key]
                if match.status == 'finished':
                    s['matches_played'] += 1
                    s['kills'] += (score.kills or 0)
                    s['placement_points'] += (score.placement_points or 0)
                    s['total_points'] += (score.total_points or 0)
                    if score.placement == 1:
                        s['wwcd'] += 1
                        
        # Sort by total points, then WWCD, then kills
        sorted_standings = sorted(standings.values(), key=lambda x: (x['total_points'], x['wwcd'], x['kills']), reverse=True)
        return sorted_standings

    def get_group_standings(self):
        """Calculates standings for groups."""
        if self.format != 'groups_knockout':
            return {}
            
        matches = self.matches.filter_by(round=0).all()
        participants = self.participants.all()
        
        standings = {}
        for p in participants:
            g_name = p.group_name or 'Unknown'
            if g_name not in standings:
                standings[g_name] = {}
                
            p_id = p.user_id if self.type == 'solo' else p.team_id
            name = p.user.username if self.type == 'solo' else p.team.name
            
            standings[g_name][p_id] = {
                'id': p_id,
                'name': name,
                'played': 0,
                'won': 0,
                'lost': 0,
                'points': 0,
                'score_diff': 0
            }
            
        for m in matches:
            g_name = m.group_name
            if not g_name or g_name not in standings:
                continue
                
            p1_id = m.user1_id if self.type == 'solo' else m.team1_id
            p2_id = m.user2_id if self.type == 'solo' else m.team2_id
            
            if m.status == 'finished':
                win_id = m.winner_user_id if self.type == 'solo' else m.winner_id
                
                if p1_id in standings[g_name]:
                    standings[g_name][p1_id]['played'] += 1
                    standings[g_name][p1_id]['score_diff'] += (m.score1 - m.score2)
                    if win_id == p1_id:
                        standings[g_name][p1_id]['won'] += 1
                        standings[g_name][p1_id]['points'] += 3
                    else:
                        standings[g_name][p1_id]['lost'] += 1
                        
                if p2_id in standings[g_name]:
                    standings[g_name][p2_id]['played'] += 1
                    standings[g_name][p2_id]['score_diff'] += (m.score2 - m.score1)
                    if win_id == p2_id:
                        standings[g_name][p2_id]['won'] += 1
                        standings[g_name][p2_id]['points'] += 3
                    else:
                        standings[g_name][p2_id]['lost'] += 1
                        
        for g_name in standings:
            standings[g_name] = sorted(
                standings[g_name].values(),
                key=lambda x: (x['points'], x['score_diff']),
                reverse=True
            )
            
        return standings

class TournamentParticipant(BaseModel):
    __tablename__ = 'tournament_participants'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), index=True, nullable=False)
    team_id       = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    seed          = db.Column(db.Integer, nullable=True)
    registered_at = db.Column(db.DateTime, default=utc_now)
    group_name    = db.Column(db.String(10), nullable=True)
    
    __table_args__ = (
        db.UniqueConstraint('tournament_id', 'user_id', name='_tourn_user_uc'),
        db.UniqueConstraint('tournament_id', 'team_id', name='_tourn_team_uc')
    )
    
    user = db.relationship('User', backref='tournaments_participated')



# ─── BATTLE ROYALE MATCHES ─────────────────────────────────
class BRMatch(BaseModel):
    __tablename__ = 'br_matches'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), index=True, nullable=False)
    stage         = db.Column(db.String(50), default='group_stage') # 'group_stage', 'survival', 'grand_finals'
    group_name    = db.Column(db.String(10), nullable=True) # Used if stage is 'group_stage'
    match_number  = db.Column(db.Integer, nullable=False)
    map_name      = db.Column(db.String(50), default='Erangel')
    status        = db.Column(db.String(20), default='pending') # pending, live, finished
    played_at     = db.Column(db.DateTime, nullable=True)
    created_at    = db.Column(db.DateTime, default=utc_now)
    
    tournament = db.relationship('Tournament', backref=db.backref('br_matches', lazy='dynamic'))

    def __repr__(self):
        return f'<BRMatch {self.stage} #{self.match_number}>'

class BRMatchScore(BaseModel):
    __tablename__ = 'br_match_scores'
    id            = db.Column(db.Integer, primary_key=True)
    match_id      = db.Column(db.Integer, db.ForeignKey('br_matches.id'), index=True, nullable=False)
    team_id       = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    placement     = db.Column(db.Integer, nullable=True)
    kills         = db.Column(db.Integer, default=0)
    placement_points = db.Column(db.Integer, default=0)
    total_points  = db.Column(db.Integer, default=0)
    
    match = db.relationship('BRMatch', backref=db.backref('scores', lazy='dynamic'))
    team  = db.relationship('Team', foreign_keys=[team_id])
    user  = db.relationship('User', foreign_keys=[user_id])
    
    __table_args__ = (
        db.UniqueConstraint('match_id', 'team_id', name='_brmatch_team_uc'),
        db.UniqueConstraint('match_id', 'user_id', name='_brmatch_user_uc')
    )

# ─── MATCHES ───────────────────────────────────────────────
class Match(BaseModel):
    __tablename__ = 'matches'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), index=True, nullable=False)
    round         = db.Column(db.Integer, nullable=False)
    match_number  = db.Column(db.Integer, nullable=False)
    team1_id      = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)
    team2_id      = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)
    score1        = db.Column(db.Integer, default=0)
    score2        = db.Column(db.Integer, default=0)
    games_data    = db.Column(db.Text, default='[]')
    winner_id     = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)
    
    user1_id      = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    user2_id      = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    winner_user_id= db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    
    status        = db.Column(db.String(20), default='pending')
    stream_url    = db.Column(db.String(255), nullable=True)
    group_name    = db.Column(db.String(10), nullable=True)
    # pending | live | finished | bye
    scheduled_at  = db.Column(db.DateTime, nullable=True)
    played_at     = db.Column(db.DateTime, nullable=True)
    created_at    = db.Column(db.DateTime, default=utc_now)

    team1  = db.relationship('Team', foreign_keys=[team1_id], backref='matches_home')
    team2  = db.relationship('Team', foreign_keys=[team2_id], backref='matches_away')
    winner = db.relationship('Team', foreign_keys=[winner_id], backref='matches_won')
    
    user1  = db.relationship('User', foreign_keys=[user1_id])
    user2  = db.relationship('User', foreign_keys=[user2_id])
    winner_user = db.relationship('User', foreign_keys=[winner_user_id])

    def __repr__(self):
        return f'<Match R{self.round} #{self.match_number}>'

    # ── VETO DE HĂRȚI (procedura standard Bo3) ──────────────────────────
    # Secvența: team1 ban, team2 ban, team1 pick, team2 pick, team1 ban,
    # team2 ban → harta rămasă devine decider automat.
    VETO_SEQUENCE = [
        ('ban',  1),  # step 0: team1 banează
        ('ban',  2),  # step 1: team2 banează
        ('pick', 1),  # step 2: team1 alege
        ('pick', 2),  # step 3: team2 alege
        ('ban',  1),  # step 4: team1 banează
        ('ban',  2),  # step 5: team2 banează
    ]

    def veto_map_pool(self):
        """Lista de hărți disponibile pentru veto (din turneu)."""
        pool = self.tournament.map_pool or ''
        maps = [m.strip() for m in pool.split(',') if m.strip()]
        return maps

    def veto_done_steps(self):
        """Numărul de acțiuni de veto deja făcute."""
        return self.vetos.filter_by().count()

    def veto_is_complete(self):
        """True dacă toți pașii din secvență au fost parcurși."""
        return self.veto_done_steps() >= len(self.VETO_SEQUENCE)

    def veto_current_team_id(self):
        """ID-ul echipei care trebuie să acționeze acum (sau None dacă s-a terminat)."""
        step = self.veto_done_steps()
        if step >= len(self.VETO_SEQUENCE):
            return None
        _, team_slot = self.VETO_SEQUENCE[step]
        return self.team1_id if team_slot == 1 else self.team2_id

    def veto_current_action(self):
        """Acțiunea curentă ('ban' sau 'pick') sau None."""
        step = self.veto_done_steps()
        if step >= len(self.VETO_SEQUENCE):
            return None
        return self.VETO_SEQUENCE[step][0]

    def veto_used_maps(self):
        """Hărțile deja banate/alese (indisponibile)."""
        return [v.map_name for v in self.vetos]

    def veto_available_maps(self):
        """Hărțile încă disponibile pentru veto."""
        used = set(self.veto_used_maps())
        return [m for m in self.veto_map_pool() if m not in used]

    def veto_state(self):
        """Snapshot complet al stării veto-ului (pentru API/SocketIO)."""
        steps = []
        for v in self.vetos.order_by(MapVeto.step):
            steps.append({
                'step': v.step,
                'action': v.action,
                'map': v.map_name,
                'team_id': v.team_id,
            })
        return {
            'match_id': self.id,
            'pool': self.veto_map_pool(),
            'available': self.veto_available_maps(),
            'steps': steps,
            'current_team_id': self.veto_current_team_id(),
            'current_action': self.veto_current_action(),
            'complete': self.veto_is_complete(),
            'team1_id': self.team1_id,
            'team2_id': self.team2_id,
        }

    def veto_selected_maps(self):
        """
        Hărțile care se vor juca, în ordine: pick-uri + decider.
        Returnează listă de nume. Goală dacă veto-ul nu e complet.
        """
        if not self.veto_is_complete():
            return []
        maps = []
        for v in self.vetos.order_by(MapVeto.step):
            if v.action in ('pick', 'decider'):
                maps.append(v.map_name)
        return maps


class TournamentChatMessage(BaseModel):
    __tablename__ = 'tournament_chat_messages'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), index=True, nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    message       = db.Column(db.Text, nullable=False)
    created_at    = db.Column(db.DateTime, default=utc_now)
    
    user = db.relationship('User', backref='tournament_messages')

class TournamentMedia(BaseModel):
    __tablename__ = 'tournament_media'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), index=True, nullable=False)
    file_name     = db.Column(db.String(100), nullable=False)
    uploaded_by   = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    created_at    = db.Column(db.DateTime, default=utc_now)
    
    user = db.relationship('User', backref='uploaded_media')

class TournamentStaff(BaseModel):
    __tablename__ = 'tournament_staff'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), index=True, nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    role          = db.Column(db.String(20), nullable=False) # 'caster' or 'moderator'
    
    user = db.relationship('User', backref='staff_roles')

class MatchVote(BaseModel):
    __tablename__ = 'match_votes'
    id            = db.Column(db.Integer, primary_key=True)
    match_id      = db.Column(db.Integer, db.ForeignKey('matches.id'), index=True, nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    vote_for      = db.Column(db.Integer, nullable=False) # 1 for player1/team1, 2 for player2/team2
    bet_amount    = db.Column(db.Integer, default=0)
    is_resolved   = db.Column(db.Boolean, default=False)
    created_at    = db.Column(db.DateTime, default=utc_now)
    
    __table_args__ = (db.UniqueConstraint('match_id', 'user_id', name='_match_user_uc'),)
    
    user = db.relationship('User', backref='match_votes')
    match = db.relationship('Match', backref='votes')

class Achievement(BaseModel):
    __tablename__ = 'achievements'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    icon        = db.Column(db.String(10), default='🏆') # Emoji or icon name
    
class UserAchievement(BaseModel):
    __tablename__ = 'user_achievements'
    id             = db.Column(db.Integer, primary_key=True)
    user_id        = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    achievement_id = db.Column(db.Integer, db.ForeignKey('achievements.id'), index=True, nullable=False)
    earned_at      = db.Column(db.DateTime, default=utc_now)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'achievement_id', name='_user_achievement_uc'),)
    
    user = db.relationship('User', backref='achievements_list')
    achievement = db.relationship('Achievement')

class MatchReport(BaseModel):
    __tablename__ = 'match_reports'
    id            = db.Column(db.Integer, primary_key=True)
    match_id      = db.Column(db.Integer, db.ForeignKey('matches.id'), index=True, nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    reason        = db.Column(db.String(50), nullable=False)
    description   = db.Column(db.Text, nullable=False)
    status        = db.Column(db.String(20), default='pending') # pending | resolved | dismissed
    created_at    = db.Column(db.DateTime, default=utc_now)
    
    user = db.relationship('User', backref='reports')
    match = db.relationship('Match', backref='reports')

class Activity(BaseModel):
    __tablename__ = 'activities'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=True)
    action_type = db.Column(db.String(50), nullable=False) # 'register', 'tournament_join', 'match_win', 'level_up'
    message     = db.Column(db.Text, nullable=False)
    icon        = db.Column(db.String(10), default='🔔')
    created_at  = db.Column(db.DateTime, default=utc_now)
    
    user = db.relationship('User', backref=db.backref('activities', lazy='dynamic'))

    def time_ago(self):
        created = self.created_at.replace(tzinfo=timezone.utc) if self.created_at.tzinfo is None else self.created_at
        now = utc_now()
        diff = now - created
        if diff.days > 0: return f"Acum {diff.days} zile"
        seconds = diff.seconds
        if seconds < 60: return "Chiar acum"
        if seconds < 3600: return f"Acum {seconds // 60} min"
        return f"Acum {seconds // 3600} ore"

    def __repr__(self):
        return f'<Activity {self.action_type} by User {self.user_id}>'


class MapVeto(BaseModel):
    """
    O acțiune de veto (ban sau pick) într-un meci.
    Procedura standard Bo3: Ban-Ban-Pick-Pick-Ban-Ban → harta rămasă = decider.
    Fiecare rând din tabel = o acțiune făcută de un căpitan.
    """
    __tablename__ = 'map_vetos'
    id          = db.Column(db.Integer, primary_key=True)
    match_id    = db.Column(db.Integer, db.ForeignKey('matches.id', ondelete='CASCADE'), index=True, nullable=False)
    step        = db.Column(db.Integer, nullable=False)   # ordinea acțiunii (0, 1, 2...)
    action      = db.Column(db.String(10), nullable=False) # 'ban' | 'pick' | 'decider'
    map_name    = db.Column(db.String(50), nullable=False)
    team_id     = db.Column(db.Integer, db.ForeignKey('teams.id'), index=True, nullable=True)  # cine a făcut acțiunea
    created_at  = db.Column(db.DateTime, default=utc_now)

    match = db.relationship('Match', backref=db.backref('vetos', lazy='dynamic', cascade='all, delete-orphan'))
    team  = db.relationship('Team', foreign_keys=[team_id])

    __table_args__ = (db.UniqueConstraint('match_id', 'step', name='_match_step_uc'),)

    def __repr__(self):
        return f'<MapVeto {self.action} {self.map_name} (match {self.match_id})>'


class AdminLog(BaseModel):
    """
    Jurnal de acțiuni administrative — pentru transparență și securitate.
    Înregistrează cine (admin) a făcut ce acțiune, asupra cui/cui.
    """
    __tablename__ = 'admin_logs'
    id          = db.Column(db.Integer, primary_key=True)
    admin_id    = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    action      = db.Column(db.String(50), nullable=False)   # 'ban_user', 'give_gp', 'delete_tournament'...
    target_type = db.Column(db.String(30), default='')        # 'user' | 'team' | 'tournament'...
    target_id   = db.Column(db.Integer, nullable=True)        # id-ul țintei
    details     = db.Column(db.String(255), default='')       # descriere lizibilă
    created_at  = db.Column(db.DateTime, default=utc_now, index=True)

    admin = db.relationship('User', foreign_keys=[admin_id], backref='admin_actions')

    def __repr__(self):
        return f'<AdminLog {self.action} by {self.admin_id}>'

    def time_ago(self):
        created = self.created_at.replace(tzinfo=timezone.utc) if self.created_at and self.created_at.tzinfo is None else self.created_at
        if not created:
            return ''
        diff = utc_now() - created
        if diff.days > 0:
            return f"Acum {diff.days} zile"
        seconds = diff.seconds
        if seconds < 60:
            return "Chiar acum"
        if seconds < 3600:
            return f"Acum {seconds // 60} min"
        return f"Acum {seconds // 3600} ore"


# ─── SHOP TRANSACTIONS ────────────────────────────────────
class ShopTransaction(BaseModel):
    """
    Istoric de tranzacții din magazin — pentru transparență și statistici.
    Înregistrează fiecare achiziție: cine, ce articol, cât a costat, când.
    Permite răspunsuri la întrebări ca „cât a cheltuit userul X?" sau
    „ce s-a vândut luna asta?", imposibile doar cu purchased_items JSON.
    """
    __tablename__ = 'shop_transactions'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, nullable=False)
    item_id     = db.Column(db.String(50), nullable=False)    # ex: 'badge_vip'
    item_name   = db.Column(db.String(100), nullable=False)   # ex: 'Insigna VIP'
    item_type   = db.Column(db.String(30), default='')        # ex: 'badge'
    price       = db.Column(db.Integer, nullable=False)        # GP cheltuiți
    created_at  = db.Column(db.DateTime, default=utc_now, index=True)

    user = db.relationship('User', foreign_keys=[user_id], backref='shop_transactions')

    def __repr__(self):
        return f'<ShopTransaction {self.item_id} by {self.user_id} for {self.price}GP>'

    def time_ago(self):
        created = self.created_at.replace(tzinfo=timezone.utc) if self.created_at and self.created_at.tzinfo is None else self.created_at
        if not created:
            return ''
        diff = utc_now() - created
        if diff.days > 0:
            return f"Acum {diff.days} zile"
        seconds = diff.seconds
        if seconds < 60:
            return "Chiar acum"
        if seconds < 3600:
            return f"Acum {seconds // 60} min"
        return f"Acum {seconds // 3600} ore"
