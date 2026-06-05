import sys
import re

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\models.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add perspective to Tournament
if 'perspective      =' not in content:
    content = content.replace(
        "map_pool    = db.Column(db.String(200), default='')",
        "map_pool    = db.Column(db.String(200), default='')\n    perspective = db.Column(db.String(50), default='FPP')"
    )

# 2. Add BRMatch and BRMatchScore models
br_models = """

# ─── BATTLE ROYALE MATCHES ─────────────────────────────────
class BRMatch(BaseModel):
    __tablename__ = 'br_matches'
    id            = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'), nullable=False)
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
    match_id      = db.Column(db.Integer, db.ForeignKey('br_matches.id'), nullable=False)
    team_id       = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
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

"""

if 'class BRMatch(' not in content:
    content = content.replace('# ─── MATCHES ───────────────────────────────────────────────', br_models + '# ─── MATCHES ───────────────────────────────────────────────')


# 3. Add BR logic to Tournament methods
br_methods = """
    def generate_br_groups(self):
        \"\"\"Generates Group Stage matches for Battle Royale.\"\"\"
        import random
        import string
        
        participants = self.participants.all()
        if not participants:
            return False
            
        p_list = list(participants)
        random.shuffle(p_list)
        
        # Divide into up to 3 groups (max 8 per group for 24 teams)
        num_groups = min(3, max(1, len(p_list) // 8))
        if num_groups == 0: num_groups = 1
        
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
                
        # Generate 3 matches for each group
        for g_idx, group in enumerate(groups):
            g_name = group_names[g_idx]
            for m_num in range(1, 4):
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
"""

if 'generate_br_groups' not in content:
    content = content.replace('def generate_groups(self):', br_methods + '\n    def generate_groups(self):')


with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("models.py patched!")
