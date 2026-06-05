from app import create_app, db
from app.models import User, Tournament, TournamentParticipant, Team, TeamMember, Match
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta, timezone

def utc_now():
    return datetime.now(timezone.utc)

app = create_app()
with app.app_context():
    print("--- Database Seeder Started ---")

    # 1. Clear existing Tournaments, Matches, Teams, Participants, Memberships
    # Keep the initial users if we can, but reset the database tables for clean data
    print("Clearing old data...")
    Match.query.delete()
    TournamentParticipant.query.delete()
    TeamMember.query.delete()
    Team.query.delete()
    Tournament.query.delete()
    db.session.commit()
    print("Cleaned up old tournaments, matches, teams, and participants.")

    # 2. Find or Create Admin User
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@gameplus.com',
            password_hash=generate_password_hash('AdminGamePlus2026!'),
            coins=2500,
            level=10,
            xp=120,
            is_admin=True,
            profile_color='#ffd700',
            bio='GamePlus System Administrator & Tournament Organizer.',
            favorite_game='CS2',
            console='PC'
        )
        db.session.add(admin)
        db.session.commit()
        print("Created Admin user: admin / AdminGamePlus2026!")
    else:
        print("Admin user already exists.")

    # 3. Create Additional Players
    usernames = ['qwertymdro', 'Whoami', 'Bling', 'Felycita', 'SniperG', 'Shadow', 'Frost', 'Matrix', 'Nexus', 'Vortex']
    players = []
    
    # We retrieve existing users first to avoid duplicates, otherwise create them
    for uname in usernames:
        u = User.query.filter_by(username=uname).first()
        if not u:
            r_level = int(1 + (hash(uname) % 15))
            u = User(
                username=uname,
                email=f"{uname}@gameplus.com",
                password_hash=generate_password_hash('password123'),
                coins=1500,
                level=r_level,
                xp=r_level * 100,
                bio=f"Gamer profesionist din Republica Moldova. Focalizat pe performanță în turnee.",
                favorite_game='CS2',
                console='PC',
                city='Chișinău'
            )
            db.session.add(u)
            db.session.commit()
            print(f"Created player user: {uname}")
        else:
            # Update existing users with nicer stats
            u.coins = max(u.coins, 1500)
            u.level = max(u.level, 3)
            db.session.commit()
            print(f"Found existing player user: {uname}")
        players.append(u)

    all_users = [admin] + players
    print(f"Total active users for matchmaking: {len(all_users)}")

    # 4. Create Teams for Team Tournaments (CS2, Valorant, LoL)
    team_data = [
        {"name": "Moldova Warriors", "tag": "MW", "game": "cs2", "owner": all_users[0]},
        {"name": "Chișinău Esports", "tag": "CE", "game": "cs2", "owner": all_users[1]},
        {"name": "Bălți Outlaws", "tag": "BO", "game": "cs2", "owner": all_users[2]},
        {"name": "Tiraspol Titans", "tag": "TT", "game": "cs2", "owner": all_users[3]},
        {"name": "Ștefan Vodă Legends", "tag": "SVL", "game": "cs2", "owner": all_users[4]},
        {"name": "Nisporeni Ninjas", "tag": "NN", "game": "cs2", "owner": all_users[5]},
        {"name": "Orhei Rangers", "tag": "OR", "game": "cs2", "owner": all_users[6]},
        {"name": "Cahul Knights", "tag": "CK", "game": "cs2", "owner": all_users[7]}
    ]

    teams = []
    for td in team_data:
        t = Team(
            name=td["name"],
            tag=td["tag"],
            game=td["game"],
            owner_id=td["owner"].id,
            description=f"Echipă oficială înscrisă pe GamePlus Moldova. Căutăm glorie!",
            wins=int(hash(td["name"]) % 15),
            losses=int(hash(td["name"]) % 10),
            elo_rating=1000 + int(hash(td["name"]) % 400),
            city="Chișinău" if "Chișinău" in td["name"] else "Bălți" if "Bălți" in td["name"] else "Tiraspol" if "Tiraspol" in td["name"] else "Cahul"
        )
        db.session.add(t)
        db.session.commit()
        
        # Add owner as team captain/member
        m = TeamMember(team_id=t.id, user_id=td["owner"].id, role='captain')
        db.session.add(m)
        db.session.commit()
        teams.append(t)
        print(f"Created Team: {t.name} (Tag: {t.tag}) with Captain {td['owner'].username}")

    # 5. Create Tournaments
    print("\n--- Creating Tournaments ---")

    # A. CS2 Tournament (Ongoing, active matches)
    t_cs2 = Tournament(
        name="GamePlus Moldova CS2 Championship",
        game="cs2",
        type="team",
        location_type="online",
        max_teams=8,
        prize_pool="5000 MDL",
        description="Cel mai mare campionat național de Counter-Strike 2 din Moldova. 8 echipe de elită luptă pentru premiul cel mare.",
        created_by=admin.id,
        status="ongoing",
        start_date=utc_now() - timedelta(days=2)
    )
    db.session.add(t_cs2)
    db.session.commit()
    print(f"Created CS2 Tournament: {t_cs2.name} (ID: {t_cs2.id})")

    # Register teams to CS2 Tournament
    for t in teams:
        tp = TournamentParticipant(tournament_id=t_cs2.id, team_id=t.id)
        db.session.add(tp)
    db.session.commit()
    print("Registered 8 teams to CS2 Tournament.")

    # Generate CS2 matches (8 teams = 4 Quarterfinal matches in Round 1)
    # Match 1: Moldova Warriors vs Chișinău Esports (Finished, MW wins)
    m1 = Match(
        tournament_id=t_cs2.id, round=1, match_number=1,
        team1_id=teams[0].id, team2_id=teams[1].id,
        score1=16, score2=11, winner_id=teams[0].id,
        status="finished", played_at=utc_now() - timedelta(days=1)
    )
    # Match 2: Bălți Outlaws vs Tiraspol Titans (Finished, BO wins)
    m2 = Match(
        tournament_id=t_cs2.id, round=1, match_number=2,
        team1_id=teams[2].id, team2_id=teams[3].id,
        score1=16, score2=13, winner_id=teams[2].id,
        status="finished", played_at=utc_now() - timedelta(days=1)
    )
    # Match 3: Ștefan Vodă Legends vs Nisporeni Ninjas (LIVE!)
    m3 = Match(
        tournament_id=t_cs2.id, round=1, match_number=3,
        team1_id=teams[4].id, team2_id=teams[5].id,
        score1=8, score2=6,
        status="live", played_at=utc_now()
    )
    # Match 4: Orhei Rangers vs Cahul Knights (Pending)
    m4 = Match(
        tournament_id=t_cs2.id, round=1, match_number=4,
        team1_id=teams[6].id, team2_id=teams[7].id,
        status="pending", scheduled_at=utc_now() + timedelta(hours=2)
    )
    db.session.add_all([m1, m2, m3, m4])
    db.session.commit()
    print("Created Quarterfinal matches for CS2 (2 finished, 1 live, 1 pending).")


    # B. Valorant Tournament (Registration status)
    t_val = Tournament(
        name="Valorant Cupa de Primăvară Moldova",
        game="valorant",
        type="team",
        location_type="online",
        max_teams=8,
        prize_pool="2500 MDL",
        description="Provocarea de primăvară pe Valorant. Înscrie-ți echipa și arată-ți abilitățile strategice.",
        created_by=admin.id,
        status="registration",
        start_date=utc_now() + timedelta(days=5)
    )
    db.session.add(t_val)
    db.session.commit()
    print(f"Created Valorant Tournament: {t_val.name}")

    # Register only 4 teams to show it's in registration and not full yet
    for t in teams[:4]:
        tp = TournamentParticipant(tournament_id=t_val.id, team_id=t.id)
        db.session.add(tp)
    db.session.commit()
    print("Registered 4/8 teams to Valorant Tournament.")


    # C. League of Legends Tournament (Finished, winner set)
    t_lol = Tournament(
        name="Moldova League of Legends Masters",
        game="league of legends",
        type="team",
        location_type="online",
        max_teams=4,
        prize_pool="10000 MDL",
        description="Competiția supremă pe Summoner's Rift. Cele mai bune 4 echipe se înfruntă.",
        created_by=admin.id,
        status="finished",
        start_date=utc_now() - timedelta(days=10),
        winner_team_id=teams[0].id # Moldova Warriors wins!
    )
    db.session.add(t_lol)
    db.session.commit()
    print(f"Created LoL Tournament: {t_lol.name}")

    # Register 4 teams
    for t in teams[:4]:
        tp = TournamentParticipant(tournament_id=t_lol.id, team_id=t.id)
        db.session.add(tp)
    db.session.commit()

    # Matches for finished LoL tournament (4 teams = 2 Semis, 1 Final)
    # Semi 1: Moldova Warriors vs Bălți Outlaws (MW wins)
    ms1 = Match(
        tournament_id=t_lol.id, round=1, match_number=1,
        team1_id=teams[0].id, team2_id=teams[2].id,
        score1=2, score2=0, winner_id=teams[0].id,
        status="finished", played_at=utc_now() - timedelta(days=9)
    )
    # Semi 2: Chișinău Esports vs Tiraspol Titans (CE wins)
    ms2 = Match(
        tournament_id=t_lol.id, round=1, match_number=2,
        team1_id=teams[1].id, team2_id=teams[3].id,
        score1=2, score2=1, winner_id=teams[1].id,
        status="finished", played_at=utc_now() - timedelta(days=9)
    )
    # Final: Moldova Warriors vs Chișinău Esports (MW wins)
    mf = Match(
        tournament_id=t_lol.id, round=2, match_number=1,
        team1_id=teams[0].id, team2_id=teams[1].id,
        score1=3, score2=1, winner_id=teams[0].id,
        status="finished", played_at=utc_now() - timedelta(days=8)
    )
    db.session.add_all([ms1, ms2, mf])
    db.session.commit()
    print("Created Finished LoL matches (Semis & Final). Set winner to Moldova Warriors.")


    # D. EA FC 24 Tournament (Solo type, ongoing/live)
    t_fc24 = Tournament(
        name="EA FC 24 Moldova Ultimate Cup",
        game="ea fc 24",
        type="solo",
        location_type="online",
        max_teams=8,
        prize_pool="3000 GP",
        description="Cupa virtuală de fotbal EA FC 24. Doar joc solo. Dovedește că ești cel mai bun manager din țară.",
        created_by=admin.id,
        status="ongoing",
        start_date=utc_now() - timedelta(hours=10)
    )
    db.session.add(t_fc24)
    db.session.commit()
    print(f"Created EA FC 24 Tournament: {t_fc24.name}")

    # Register 8 users (solo type!)
    for u in all_users[:8]:
        tp = TournamentParticipant(tournament_id=t_fc24.id, user_id=u.id)
        db.session.add(tp)
    db.session.commit()
    print("Registered 8 players to EA FC 24 Tournament.")

    # Generate EA FC 24 matches (Round 1 = 4 solo matches)
    # Match 1: admin vs qwertymdro (Finished, admin wins)
    mfc1 = Match(
        tournament_id=t_fc24.id, round=1, match_number=1,
        user1_id=all_users[0].id, user2_id=all_users[1].id,
        score1=3, score2=2, winner_user_id=all_users[0].id,
        status="finished", played_at=utc_now() - timedelta(hours=8)
    )
    # Match 2: Whoami vs Bling (Finished, Whoami wins)
    mfc2 = Match(
        tournament_id=t_fc24.id, round=1, match_number=2,
        user1_id=all_users[2].id, user2_id=all_users[3].id,
        score1=4, score2=1, winner_user_id=all_users[2].id,
        status="finished", played_at=utc_now() - timedelta(hours=6)
    )
    # Match 3: Felycita vs SniperG (LIVE!)
    mfc3 = Match(
        tournament_id=t_fc24.id, round=1, match_number=3,
        user1_id=all_users[4].id, user2_id=all_users[5].id,
        score1=1, score2=1,
        status="live", played_at=utc_now()
    )
    # Match 4: Shadow vs Frost (Pending)
    mfc4 = Match(
        tournament_id=t_fc24.id, round=1, match_number=4,
        user1_id=all_users[6].id, user2_id=all_users[7].id,
        status="pending", scheduled_at=utc_now() + timedelta(hours=4)
    )
    db.session.add_all([mfc1, mfc2, mfc3, mfc4])
    db.session.commit()
    print("Created EA FC 24 Matches (2 finished, 1 live, 1 pending).")


    # E. Dota 2 Tournament (Registration status)
    t_dota = Tournament(
        name="Dota 2 Moldova Cup",
        game="dota 2",
        type="team",
        location_type="online",
        max_teams=8,
        prize_pool="4000 MDL",
        description="Lupta pentru Aegis în turneul Dota 2 Moldova. Confruntare de strategii complexe.",
        created_by=admin.id,
        status="registration",
        start_date=utc_now() + timedelta(days=12)
    )
    db.session.add(t_dota)
    db.session.commit()
    print(f"Created Dota 2 Tournament: {t_dota.name}")

    print("\n--- Seeding Completed Successfully! ---")
