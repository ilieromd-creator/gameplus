from app import create_app, db
from app.models import Team, TeamInvite, User, Friendship

app = create_app()
with app.app_context():
    print("USERS:")
    for u in User.query.all():
        print(f"  ID: {u.id}, Username: {u.username}")
    print("\nTEAMS:")
    for t in Team.query.all():
        print(f"  ID: {t.id}, Name: {t.name}, Owner ID: {t.owner_id}")
    print("\nTEAM INVITES:")
    for ti in TeamInvite.query.all():
        print(f"  ID: {ti.id}, Team: {ti.team.name if ti.team else 'None'}, User: {ti.user.username if ti.user else 'None'}, Status: {ti.status}, Type: {ti.type}")
    print("\nFRIENDSHIPS:")
    for f in Friendship.query.all():
        print(f"  ID: {f.id}, User ID: {f.user_id}, Friend ID: {f.friend_id}, Status: {f.status}")
