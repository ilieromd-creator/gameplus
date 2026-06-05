import os
import sys

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import User, Team, Tournament, TournamentParticipant, Match, Notification, Friendship

app = create_app()

def clear_data():
    with app.app_context():
        print("Clearing data from database...")
        
        first_user = User.query.first()
        if not first_user:
            print("No user exists!")
            return
            
        keep_user_id = first_user.id
        
        db.session.query(Match).delete()
        db.session.query(TournamentParticipant).delete()
        db.session.query(Tournament).delete()
        
        db.session.query(Team).delete()
        
        db.session.query(Friendship).delete()
        db.session.query(Notification).delete()
        
        db.session.query(User).filter(User.id != keep_user_id).delete()
        
        db.session.commit()
        print("Data cleared successfully, except the first user!")

if __name__ == '__main__':
    clear_data()
