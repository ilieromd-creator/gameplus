from app import socketio
from flask_socketio import emit, join_room

@socketio.on('joinMatch')
def handle_join_match(match_id):
    join_room(f'match_{match_id}')
    print(f'User joined match_{match_id}')

@socketio.on('sendMessage')
def handle_send_message(data):
    # data = { 'matchId': 1, 'username': 'John', 'message': 'Hello' }
    emit('newMessage', data, to=f"match_{data['matchId']}")

@socketio.on('joinTeam')
def handle_join_team(team_id):
    join_room(f'team_{team_id}')
    print(f'User joined team_{team_id}')

@socketio.on('sendTeamMessage')
def handle_send_team_message(data):
    # data = { 'teamId': 1, 'username': 'John', 'message': 'Hello' }
    emit('newTeamMessage', data, to=f"team_{data['teamId']}")

@socketio.on('joinTournament')
def handle_join_tournament(tournament_id):
    join_room(f'tournament_{tournament_id}')
    print(f'User joined tournament_{tournament_id}')


@socketio.on('joinVeto')
def handle_join_veto(match_id):
    """Un utilizator intră în camera de veto a unui meci (pentru update-uri live)."""
    join_room(f'match_{match_id}')
    print(f'User joined veto room match_{match_id}')
