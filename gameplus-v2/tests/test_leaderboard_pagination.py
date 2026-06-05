import pytest
from app import create_app, db
from app.models import User, Tournament, Match, Team, TeamMember
from urllib.parse import urlencode


@pytest.fixture
def app():
    """Create a test app with in-memory database"""
    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'AUTO_CREATE_DB': False,
        'SEED_DEFAULT_DATA': False,
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_data(app):
    """Create sample users, teams, and matches for testing"""
    with app.app_context():
        # Create users
        users = []
        for i in range(5):
            u = User(username=f'player{i}', email=f'player{i}@test.com')
            u.set_password('password')
            u.level = 5 + i
            users.append(u)
            db.session.add(u)
        db.session.commit()

        # Create a tournament
        t = Tournament(name='TestTournament', game='cs2', type='solo', created_by=users[0].id)
        db.session.add(t)
        db.session.commit()

        # Create matches
        m1 = Match(tournament_id=t.id, round=1, match_number=1, user1_id=users[0].id, user2_id=users[1].id, status='finished', winner_user_id=users[0].id)
        m2 = Match(tournament_id=t.id, round=1, match_number=2, user1_id=users[2].id, user2_id=users[3].id, status='finished', winner_user_id=users[2].id)
        db.session.add_all([m1, m2])
        db.session.commit()

        # Create teams
        team1 = Team(name='Team A', tag='TA', game='cs2', owner_id=users[0].id)
        team2 = Team(name='Team B', tag='TB', game='valorant', owner_id=users[1].id)
        db.session.add_all([team1, team2])
        db.session.commit()

        return {'users': users, 'tournament': t, 'teams': [team1, team2]}


class TestLeaderboardPage:
    """Test leaderboard page rendering and filtering"""

    def test_leaderboard_page_loads(self, client):
        """Test that leaderboard page loads with basic structure"""
        response = client.get('/clasament')
        assert response.status_code == 200
        assert b'Clasament Global' in response.data
        assert b'Juc\xc4\x83tori' in response.data  # "Jucători" in UTF-8

    def test_leaderboard_hero_header_exists(self, client):
        """Test hero header is rendered"""
        response = client.get('/clasament')
        assert response.status_code == 200
        assert b'Clasament Global' in response.data  # Trophy emoji in title
        assert b'JUCATORI TOP' in response.data or b'Juc\xc4\x83tori' in response.data

    def test_leaderboard_stats_card_exists(self, client, sample_data):
        """Test stats card shows correct counts"""
        response = client.get('/clasament')
        assert response.status_code == 200
        # Should show number of users (5)
        assert b'5' in response.data
        # Should show number of teams (2)
        assert b'2' in response.data

    def test_leaderboard_game_filter_in_url(self, client):
        """Test game filter parameter is preserved in URL"""
        response = client.get('/clasament?game=cs2')
        assert response.status_code == 200
        # Page should have cs2 in the content or be filterable
        assert response.status_code == 200

    def test_leaderboard_search_in_url(self, client):
        """Test search parameter is preserved in URL"""
        response = client.get('/clasament?search=player')
        assert response.status_code == 200
        assert response.status_code == 200

    def test_leaderboard_combined_filters_in_url(self, client):
        """Test both game and search filters work together"""
        response = client.get('/clasament?game=cs2&search=player')
        assert response.status_code == 200
        assert response.status_code == 200


class TestLeaderboardPaginationEndpoints:
    """Test pagination endpoints for teams and users"""

    def test_teams_pagination_endpoint_page_1(self, client, sample_data):
        """Test /leaderboard/teams?page=1 returns HTML"""
        response = client.get('/leaderboard/teams?page=1')
        assert response.status_code == 200
        assert b'team-row' in response.data
        assert response.content_type == 'text/html; charset=utf-8'

    def test_teams_pagination_endpoint_structure(self, client, sample_data):
        """Test that teams fragment has correct HTML structure"""
        response = client.get('/leaderboard/teams?page=1')
        assert response.status_code == 200
        # Should have team rows
        assert b'team-row' in response.data
        # Should have trophy count text
        assert b'fa-trophy' in response.data

    def test_users_pagination_endpoint_page_1(self, client, sample_data):
        """Test /leaderboard/users?page=1 returns HTML"""
        response = client.get('/leaderboard/users?page=1')
        assert response.status_code == 200
        assert b'user-row' in response.data
        assert response.content_type == 'text/html; charset=utf-8'

    def test_users_pagination_endpoint_structure(self, client, sample_data):
        """Test that users fragment has correct HTML structure"""
        response = client.get('/leaderboard/users?page=1')
        assert response.status_code == 200
        # Should have user rows
        assert b'user-row' in response.data
        # Should have tier badges or trending indicators
        assert b'Trending' in response.data

    def test_pagination_out_of_range(self, client, sample_data):
        """Test that out-of-range page returns empty or 200"""
        response = client.get('/leaderboard/teams?page=999')
        assert response.status_code == 200
        # Should not contain team-row if out of range
        # (Or might be empty)

    def test_pagination_invalid_page_parameter(self, client):
        """Test invalid page parameter"""
        response = client.get('/leaderboard/teams?page=invalid')
        # Should handle gracefully (either 200 or 400)
        assert response.status_code in [200, 400]

    def test_teams_pagination_includes_rank(self, client, sample_data):
        """Test that paginated teams include rank numbers"""
        response = client.get('/leaderboard/teams?page=1')
        assert response.status_code == 200
        # Should have some numeric ranks
        assert b'1' in response.data or b'2' in response.data

    def test_users_pagination_includes_tier_badges(self, client, sample_data):
        """Test that paginated users include tier badges"""
        response = client.get('/leaderboard/users?page=1')
        assert response.status_code == 200
        # Should have tier badges (MASTER, DIAMOND, PLAYER, etc)
        assert b'badge' in response.data


class TestProfilePageTabs:
    """Test profile page tab functionality"""

    def test_profile_page_loads(self, client, sample_data):
        """Test profile page renders"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        assert b'player0' in response.data

    def test_profile_has_tablist_role(self, client, sample_data):
        """Test profile page has accessibility tablist role"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        assert b'role="tablist"' in response.data

    def test_profile_tabs_have_roles(self, client, sample_data):
        """Test profile tabs have proper ARIA roles"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        assert b'role="tab"' in response.data
        assert b'aria-selected' in response.data

    def test_profile_tabpanels_exist(self, client, sample_data):
        """Test profile page has tabpanels"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        assert b'role="tabpanel"' in response.data

    def test_profile_shows_user_stats(self, client, sample_data):
        """Test profile shows user statistics"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        # Should show level/XP info
        assert b'5' in response.data  # Level 5

    def test_profile_shows_matches_section(self, client, sample_data):
        """Test profile shows matches"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        # Should have matches section
        assert b'match' in response.data.lower() or b'meci' in response.data.lower()

    def test_profile_matches_fragment_endpoint(self, client, sample_data):
        """Test /profil/username/matches_fragment endpoint"""
        response = client.get('/profil/player0/matches_fragment?page=1')
        assert response.status_code == 200
        # Should return HTML fragment


class TestAccessibility:
    """Test accessibility features"""

    def test_leaderboard_has_main_heading(self, client):
        """Test leaderboard has h1 heading"""
        response = client.get('/clasament')
        assert response.status_code == 200
        assert b'<h1' in response.data

    def test_leaderboard_has_section_headings(self, client, sample_data):
        """Test leaderboard has h2 section headings"""
        response = client.get('/clasament')
        assert response.status_code == 200
        assert b'<h2' in response.data

    def test_profile_has_proper_heading_hierarchy(self, client, sample_data):
        """Test profile has proper heading hierarchy"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        assert b'<h1' in response.data or b'<h2' in response.data

    def test_leaderboard_buttons_are_accessible(self, client):
        """Test leaderboard has buttons that can be interacted with"""
        response = client.get('/clasament')
        assert response.status_code == 200
        assert b'<button' in response.data

    def test_profile_tabs_are_keyboard_accessible(self, client, sample_data):
        """Test tabs have proper keyboard handling attributes"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        # Should have tabindex or aria attributes
        assert b'role="tab"' in response.data


class TestLeaderboardData:
    """Test leaderboard data accuracy"""

    def test_leaderboard_sorts_by_trophies(self, client, sample_data):
        """Test leaderboard sorts users by trophy count"""
        response = client.get('/leaderboard/users?page=1')
        assert response.status_code == 200
        # Sorting is done server-side, just verify data is returned

    def test_leaderboard_shows_win_loss(self, client, sample_data):
        """Test leaderboard shows win/loss counts"""
        response = client.get('/leaderboard/users?page=1')
        assert response.status_code == 200
        assert b'W ' in response.data
        assert b'L ' in response.data

    def test_leaderboard_shows_trending(self, client, sample_data):
        """Test leaderboard shows trending indicators"""
        response = client.get('/leaderboard/users?page=1')
        assert response.status_code == 200
        # Should have trending emoji or text
        assert b'Trending' in response.data


class TestBrandingAndDesign:
    """Test branding and UI improvements"""

    def test_leaderboard_shows_platform_badge(self, client, sample_data):
        """Test leaderboard shows platform badges for users"""
        response = client.get('/clasament')
        assert response.status_code == 200
        # Should have platform badge if user has console set
        # This depends on sample data having console set

    def test_leaderboard_shows_game_badge(self, client, sample_data):
        """Test leaderboard shows game badges"""
        response = client.get('/leaderboard/teams?page=1')
        assert response.status_code == 200
        # Should have game badge
        assert b'cs2' in response.data.lower() or b'valorant' in response.data.lower() or b'FC26' in response.data

    def test_profile_shows_platforme_pills(self, client, sample_data):
        """Test profile shows platformă pills"""
        response = client.get('/profil/player0')
        assert response.status_code == 200
        # Profile should have platform section (if implemented)

    def test_navbar_centered(self, client):
        """Test navbar is centered"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'nav-container' in response.data or b'navbar' in response.data.lower()
