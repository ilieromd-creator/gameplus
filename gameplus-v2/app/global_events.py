from flask_socketio import emit, join_room, leave_room
from app import socketio, db
from app.models import User, DirectMessage
from flask_login import current_user
import datetime

@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        join_room(f"user_{current_user.id}")
        current_user.last_seen = datetime.datetime.now(datetime.timezone.utc)
        db.session.commit()
        
        # Notify friends that user is online
        from app.models import Friendship
        friendships = Friendship.query.filter(
            ((Friendship.user_id == current_user.id) | (Friendship.friend_id == current_user.id)) &
            (Friendship.status == 'accepted')
        ).all()
        
        for f in friendships:
            friend_id = f.friend_id if f.user_id == current_user.id else f.user_id
            emit('friend_online', {'username': current_user.username, 'id': current_user.id}, room=f"user_{friend_id}")
            
        print(f"User {current_user.username} connected and joined room user_{current_user.id}")

@socketio.on('disconnect')
def handle_disconnect():
    if current_user.is_authenticated:
        leave_room(f"user_{current_user.id}")
        current_user.last_seen = datetime.datetime.now(datetime.timezone.utc)
        db.session.commit()
        print(f"User {current_user.username} disconnected")


@socketio.on('joinUser')
def handle_join_user(uid):
    """
    Permite clienților fără sesiune Flask-Login (aplicația mobilă) să intre în
    propria cameră 'user_<uid>', ca să primească evenimente 'new_dm' și
    'notification:new' în timp real. Actualizează și last_seen (status online).
    """
    if uid is None:
        return
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return
    join_room(f"user_{uid}")
    u = User.query.get(uid)
    if u:
        u.last_seen = datetime.datetime.now(datetime.timezone.utc)
        db.session.commit()

@socketio.on('send_dm')
def handle_send_dm(data):
    if not current_user.is_authenticated:
        return
        
    receiver_id = data.get('receiver_id')
    message_text = data.get('message')
    
    if receiver_id and message_text:
        import html
        sanitized_message = html.escape(message_text.strip())
        
        dm = DirectMessage(
            sender_id=current_user.id,
            receiver_id=receiver_id,
            message=sanitized_message
        )
        db.session.add(dm)
        db.session.flush()  # get dm.id without committing
        
        # ── Create a Notification for the receiver ──────────────
        from app.models import Notification
        notif = Notification(
            user_id=receiver_id,
            title=f'Mesaj nou de la {current_user.username}',
            message=sanitized_message[:100] + ('...' if len(sanitized_message) > 100 else ''),
            type='message',
            action_url=f'/mesaje?user={current_user.username}'
        )
        db.session.add(notif)
        db.session.commit()
        
        message_data = {
            'id': dm.id,
            'sender_id': current_user.id,
            'sender_username': current_user.username,
            'sender_avatar': current_user.avatar_file,
            'receiver_id': receiver_id,
            'message': dm.message,
            'created_at': dm.created_at.strftime('%H:%M')
        }
        
        # Emit DM to receiver
        emit('new_dm', message_data, room=f"user_{receiver_id}")
        # Emit DM to sender (update their own UI)
        emit('new_dm', message_data, room=f"user_{current_user.id}")
        
        # ── Push notification socket event to receiver ──────────
        emit('notification:new', {
            'id': notif.id,
            'title': notif.title,
            'message': notif.message,
            'type': 'message',
            'action_url': notif.action_url,
            'created_at': notif.created_at.strftime('%H:%M'),
            'play_sound': True
        }, room=f"user_{receiver_id}")
