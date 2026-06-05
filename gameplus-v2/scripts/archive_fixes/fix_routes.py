import os

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\main\routes.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# find the line `    if current_user.is_authenticated:\n`
start_idx = 0
for i, line in enumerate(lines):
    if line.strip() == 'if current_user.is_authenticated:':
        start_idx = i
        break

rest_of_file = ''.join(lines[start_idx:])

header = """from datetime import datetime, timezone
from flask import render_template, abort, redirect, url_for, flash, session
from flask_login import current_user, login_required
from app.main import main
from app.models import Tournament, Match, User, Team, Friendship, TeamInvite, RecruitmentPost, TeamMember
from app import db
from app.translations import TRANSLATIONS

GAMES = {
    'cs2':      {'name': 'CS2',      'color': '#f5a623', 'icon': 'fa-solid fa-crosshairs', 'desc': 'Counter-Strike 2'},
    'valorant': {'name': 'Valorant', 'color': '#ff4655', 'icon': 'fa-solid fa-bolt', 'desc': 'Valorant'},
    'dota2':    {'name': 'Dota 2',   'color': '#c23c2a', 'icon': 'fa-solid fa-shield-halved', 'desc': 'Dota 2'},
    'fc26':     {'name': 'EA FC 26', 'color': '#00a550', 'icon': 'fa-solid fa-futbol', 'desc': 'EA FC 26'},
    'pubg':     {'name': 'PUBG',     'color': '#f5c518', 'icon': 'fa-solid fa-gun', 'desc': 'PUBG: Battlegrounds'},
    'lol':      {'name': 'League of Legends', 'color': '#005a82', 'icon': 'fa-solid fa-dragon', 'desc': 'League of Legends'},
    'apex':     {'name': 'Apex Legends', 'color': '#ff0000', 'icon': 'fa-solid fa-person-running', 'desc': 'Apex Legends'},
    'fortnite': {'name': 'Fortnite', 'color': '#00a2ff', 'icon': 'fa-brands fa-fort-awesome', 'desc': 'Fortnite'},
    'efootball': {'name': 'eFootball', 'color': '#112255', 'icon': 'fa-solid fa-futbol', 'desc': 'eFootball'},
    'efootball_mobile': {'name': 'eFootball Mobile', 'color': '#112255', 'icon': 'fa-solid fa-mobile-screen', 'desc': 'eFootball Mobile'},
    'pubg_mobile': {'name': 'PUBG Mobile', 'color': '#f5c518', 'icon': 'fa-solid fa-mobile-screen', 'desc': 'PUBG Mobile'},
    'clash_royale': {'name': 'Clash Royale', 'color': '#5588ff', 'icon': 'fa-solid fa-crown', 'desc': 'Clash Royale'},
    'rocket_league': {'name': 'Rocket League', 'color': '#00a2ff', 'icon': 'fa-solid fa-car', 'desc': 'Rocket League'},
    'brawl_stars': {'name': 'Brawl Stars', 'color': '#ffcc00', 'icon': 'fa-solid fa-star', 'desc': 'Brawl Stars'},
}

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

@main.before_app_request
def check_daily_reward():
    from flask_login import current_user
    from app import db
    from datetime import datetime
    
"""

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(header + rest_of_file)

print("routes.py fixed successfully.")
