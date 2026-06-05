import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from config import config, DevelopmentConfig

class TestConfig(DevelopmentConfig):
    SQLALCHEMY_DATABASE_URI = 'sqlite:///test_gameplus.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False

config['test'] = TestConfig

from app import create_app, db
from app.models import User, Achievement, UserAchievement, Friendship, Tournament, Match, MatchVote, Team, TeamMember, Activity, Notification
from app.main.utils import add_xp, grant_achievement, create_default_achievements
from app.tournaments.routes import get_user_votes_count
from datetime import datetime

def run_simulation():
    app = create_app('test')
    
    with app.app_context():
        print("=== Initializing Test Database ===")
        db.drop_all()
        db.create_all()
        create_default_achievements()
        
        # Verify achievements are loaded
        all_achs = Achievement.query.all()
        print(f"Loaded {len(all_achs)} default achievements:")
        for ach in all_achs:
            print(f"  - {ach.icon} {ach.name}: {ach.description}")
            
        print("\n=== Creating Test Users ===")
        user1 = User(username="GamerOne", email="one@gameplus.md", level=1, xp=0)
        user1.set_password("pass123")
        user2 = User(username="GamerTwo", email="two@gameplus.md", level=1, xp=0)
        user2.set_password("pass123")
        
        db.session.add_all([user1, user2])
        db.session.commit()
        print(f"Created {user1.username} (Level {user1.level}, XP {user1.xp})")
        print(f"Created {user2.username} (Level {user2.level}, XP {user2.xp})")
        
        print("\n=== Testing XP System ===")
        # Test 1: Add small amount
        add_xp(user1.id, 200)
        print(f"Added 200 XP to {user1.username} -> Level {user1.level}, XP {user1.xp} (Expected: Level 1, XP 200)")
        
        # Test 2: Trigger Level Up
        add_xp(user1.id, 400)
        print(f"Added 400 XP to {user1.username} -> Level {user1.level}, XP {user1.xp} (Expected: Level 2, XP 100)")
        
        # Test 3: Multiple Level Ups
        # Level 2 needs 1000 XP (level * 500 = 1000). Level 3 needs 1500 XP.
        # User has 100 XP. Let's add 2500 XP. Total XP = 2600.
        # Level 2 needs 1000 -> remaining 1600, level 3.
        # Level 3 needs 1500 -> remaining 100, level 4.
        add_xp(user1.id, 2500)
        print(f"Added 2500 XP to {user1.username} -> Level {user1.level}, XP {user1.xp} (Expected: Level 4, XP 100)")
        
        # Check notifications for level ups
        notifs = Notification.query.filter_by(user_id=user1.id).all()
        print(f"Level up notifications for {user1.username}:")
        for n in notifs:
            print(f"  - [{n.title}] {n.message}")
            
        print("\n=== Testing Achievements & XP Reward ===")
        # Grant Challenger achievement
        grant_achievement(user1.id, "Challenger")
        # Challenger should grant +200 XP.
        # User1 was Level 4, XP 100. Adding 200 XP -> Level 4, XP 300.
        print(f"Granted 'Challenger' to {user1.username} -> Level {user1.level}, XP {user1.xp} (Expected: Level 4, XP 300)")
        has_challenger = UserAchievement.query.filter_by(user_id=user1.id).join(Achievement).filter(Achievement.name == 'Challenger').first()
        print(f"Has 'Challenger' achievement in DB? {'Yes' if has_challenger else 'No'}")
        
        print("\n=== Testing Friendship Milestone ('Prietenos') ===")
        # User1 needs 3 friends. Let's create dummy users and accept requests.
        dummy1 = User(username="Dummy1", email="d1@gp.md")
        dummy1.set_password("pass123")
        dummy2 = User(username="Dummy2", email="d2@gp.md")
        dummy2.set_password("pass123")
        db.session.add_all([dummy1, dummy2])
        db.session.commit()
        
        # We manually insert friendships and set status accepted
        f1 = Friendship(user_id=user1.id, friend_id=user2.id, status='accepted')
        f2 = Friendship(user_id=user1.id, friend_id=dummy1.id, status='accepted')
        f3 = Friendship(user_id=user1.id, friend_id=dummy2.id, status='accepted')
        db.session.add_all([f1, f2, f3])
        db.session.commit()
        
        # Now trigger the check from respond_friend_request logic:
        def check_friend_achievement(uid):
            count = Friendship.query.filter(
                ((Friendship.user_id == uid) | (Friendship.friend_id == uid)) & 
                (Friendship.status == 'accepted')
            ).count()
            if count >= 3:
                grant_achievement(uid, 'Prietenos')
                
        check_friend_achievement(user1.id)
        
        has_prietenos = UserAchievement.query.filter_by(user_id=user1.id).join(Achievement).filter(Achievement.name == 'Prietenos').first()
        print(f"Has 'Prietenos' achievement? {'Yes' if has_prietenos else 'No'} (Expected: Yes)")
        # User1 was Level 4, XP 300. +200 XP -> Level 4, XP 500.
        # But wait! Level 4 needs 4 * 500 = 2000 XP to level up. So level 4, XP 500.
        print(f"User1 Level: {user1.level}, XP: {user1.xp} (Expected: Level 4, XP 500)")
        
        print("\n=== Testing Match Play, Win & Votes XP ===")
        # Create tournament and match
        t = Tournament(name="Cupa Test", game="CS2", type="solo", status="ongoing", max_teams=8, created_by=user1.id)
        db.session.add(t)
        db.session.commit()
        
        m = Match(tournament_id=t.id, round=1, match_number=101, user1_id=user1.id, user2_id=user2.id, status='live')
        db.session.add(m)
        db.session.commit()
        
        # Simulating Votes
        # Let's add 5 votes for user1
        for i in range(5):
            voter = User(username=f"Voter{i}", email=f"v{i}@gp.md")
            voter.set_password("pass123")
            db.session.add(voter)
            db.session.commit()
            
            # Simulated voting logic
            existing = MatchVote.query.filter_by(match_id=m.id, user_id=voter.id).first()
            if not existing:
                v = MatchVote(match_id=m.id, user_id=voter.id, vote_for=1) # 1 for user1
                db.session.add(v)
                add_xp(voter.id, 50) # Voter gets +50 XP
        db.session.commit()
        
        # Check user1 votes count and trigger achievement check
        v_count = get_user_votes_count(user1.id)
        print(f"User1 votes received: {v_count} (Expected: 5)")
        if v_count >= 5:
            grant_achievement(user1.id, 'Colepționar de Inimi')
            
        has_hearts = UserAchievement.query.filter_by(user_id=user1.id).join(Achievement).filter(Achievement.name == 'Colepționar de Inimi').first()
        print(f"Has 'Colepționar de Inimi' achievement? {'Yes' if has_hearts else 'No'} (Expected: Yes)")
        # User1 was Level 4, XP 500. +200 XP -> Level 4, XP 700.
        print(f"User1 Level: {user1.level}, XP: {user1.xp} (Expected: Level 4, XP 700)")
        
        # Simulating Match Score update (User1 wins)
        m.score1 = 16
        m.score2 = 12
        m.winner_user_id = user1.id
        m.status = 'finished'
        m.played_at = datetime.utcnow()
        
        # Run general achievements & match XP logic from update_score:
        users_to_check = [m.user1_id, m.user2_id]
        winners = [user1.id]
        for uid in users_to_check:
            if uid:
                add_xp(uid, 100) # Play XP
                if uid in winners:
                    add_xp(uid, 150) # Win XP
                grant_achievement(uid, 'Primul Pas')
                
        db.session.commit()
        
        # User1 wins match: +100 play XP, +150 win XP, +200 'Primul Pas' achievement = +450 XP.
        # User1 was Level 4, XP 700. +450 XP -> Level 4, XP 1150.
        # User2 plays match: +100 play XP, +200 'Primul Pas' achievement = +300 XP.
        # User2 was Level 1, XP 0. +300 XP -> Level 1, XP 300.
        print(f"After match finished:")
        print(f"  - {user1.username} Level: {user1.level}, XP: {user1.xp} (Expected: Level 4, XP 1150)")
        print(f"  - {user2.username} Level: {user2.level}, XP: {user2.xp} (Expected: Level 1, XP 300)")
        print(f"  - Has 'Primul Pas' for {user1.username}? {'Yes' if UserAchievement.query.filter_by(user_id=user1.id).join(Achievement).filter(Achievement.name == 'Primul Pas').first() else 'No'}")
        print(f"  - Has 'Primul Pas' for {user2.username}? {'Yes' if UserAchievement.query.filter_by(user_id=user2.id).join(Achievement).filter(Achievement.name == 'Primul Pas').first() else 'No'}")
        
        # Simulating 9 more matches for user1 to unlock 'Veteran'
        print("\n=== Simulating 9 more matches for GamerOne to unlock 'Veteran' ===")
        for i in range(9):
            match_i = Match(tournament_id=t.id, round=1, match_number=200+i, user1_id=user1.id, user2_id=user2.id, status='finished', played_at=datetime.utcnow())
            db.session.add(match_i)
        db.session.commit()
        
        # Trigger Veteran check
        m_count = Match.query.filter(
            ((Match.user1_id == user1.id) | (Match.user2_id == user1.id)) & 
            (Match.status == 'finished')
        ).count()
        print(f"Total finished matches for {user1.username}: {m_count} (Expected: 10)")
        if m_count >= 10:
            grant_achievement(user1.id, 'Veteran')
            
        has_veteran = UserAchievement.query.filter_by(user_id=user1.id).join(Achievement).filter(Achievement.name == 'Veteran').first()
        print(f"Has 'Veteran' achievement? {'Yes' if has_veteran else 'No'} (Expected: Yes)")
        
        print("\n=== Activity Log Verification ===")
        activities = Activity.query.all()
        print(f"Total activities logged: {len(activities)}")
        for act in activities[-5:]:
            print(f"  - [{act.action_type}] {act.message}")
            
    print("\n=== Simulation Complete! ===")
    
    # Cleanup test database file
    try:
        os.remove("instance/test_gameplus.db")
        print("Temporary test database removed.")
    except Exception as e:
        # Check if it was saved directly in app directory or workspace root
        if os.path.exists("test_gameplus.db"):
            os.remove("test_gameplus.db")
            print("Temporary test database removed from root.")
        else:
            print(f"Could not remove test database: {e}")

if __name__ == '__main__':
    run_simulation()
