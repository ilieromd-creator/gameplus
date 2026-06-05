import os

leaderboard_html = """{% extends 'base.html' %}
{% block title %}Clasament{% endblock %}
{% block content %}
<div class="container" style="padding-top: 40px;">

  <!-- LIVE TICKER -->
  {% if recent_matches %}
  <div style="background: rgba(0,229,255,0.05); border-top: 1px solid rgba(0,229,255,0.2); border-bottom: 1px solid rgba(0,229,255,0.2); padding: 8px 0; overflow: hidden; white-space: nowrap; margin-bottom: 30px; display: flex; align-items: center;">
    <div style="background: var(--cyan); color: #000; padding: 2px 8px; font-weight: 900; font-size: 11px; margin-right: 15px; border-radius: 3px; z-index: 2;">LIVE NOW</div>
    <marquee scrollamount="5" style="color: var(--text2); font-family: 'JetBrains Mono', monospace; font-size: 13px;">
      {% for m in recent_matches %}
        <span style="margin-right: 40px;">
          🔥 <strong>{{ m.tournament.game.upper() if m.tournament else 'MATCH' }}</strong>: 
          {% if m.tournament and m.tournament.type == 'solo' %}
            {{ m.user1.username if m.user1 else 'TBD' }} vs {{ m.user2.username if m.user2 else 'TBD' }} 
            <span style="color:var(--cyan);">(Scor: {{ m.score1 }}-{{ m.score2 }})</span>
          {% else %}
            {{ m.team1.name if m.team1 else 'TBD' }} vs {{ m.team2.name if m.team2 else 'TBD' }} 
            <span style="color:var(--cyan);">(Scor: {{ m.score1 }}-{{ m.score2 }})</span>
          {% endif %}
        </span>
      {% endfor %}
    </marquee>
  </div>
  {% endif %}

  <!-- HERO HEADER -->
  <div style="text-align:center; margin-bottom:30px;">
    <h1 style="font-size:48px; font-weight:900; margin-bottom:12px; letter-spacing:-1px; color:#fff;">🏆 Clasament Global</h1>
    <p style="font-size:14px; color:var(--text2); text-transform:uppercase; letter-spacing:1px; margin-bottom:10px;">Jucători Top · Echipe Top · Trending 7 zile</p>
  </div>

  <!-- STATS & RIVALRY ROW -->
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 40px;">
      <!-- STATS CARD -->
      <div style="background:linear-gradient(135deg, rgba(0,229,255,0.08), rgba(255,0,85,0.06)); border:1px solid rgba(0,229,255,0.15); border-radius:8px; padding:20px; display:grid; grid-template-columns:repeat(3, 1fr); gap:20px; text-align:center; align-items: center;">
        <div>
          <div style="font-size:32px; font-weight:900; color:var(--cyan);">{{ users|length }}</div>
          <div style="font-size:11px; color:var(--text2); text-transform:uppercase; font-weight:700; margin-top:6px;">Jucători</div>
        </div>
        <div>
          <div style="font-size:32px; font-weight:900; color:#00ff66;">{{ teams|length }}</div>
          <div style="font-size:11px; color:var(--text2); text-transform:uppercase; font-weight:700; margin-top:6px;">Echipe</div>
        </div>
        <div>
          <div style="font-size:32px; font-weight:900; color:#ffaa00;">{{ users|selectattr('elo', 'gt', 1000)|list|length }}</div>
          <div style="font-size:11px; color:var(--text2); text-transform:uppercase; font-weight:700; margin-top:6px;">Competitivi</div>
        </div>
      </div>

      <!-- RIVALRY WIDGET -->
      {% if rivalry %}
      <div style="background: linear-gradient(135deg, rgba(255,0,85,0.1), rgba(0,0,0,0.8)); border: 1px solid rgba(255,0,85,0.3); border-radius: 8px; padding: 20px; text-align: center; display: flex; flex-direction: column; justify-content: center; position: relative; overflow: hidden;">
          <div style="position: absolute; top: -10px; right: -10px; font-size: 80px; opacity: 0.05;"><i class="fa-solid fa-bolt"></i></div>
          <div style="font-size: 11px; color: #ff0055; text-transform: uppercase; font-weight: 900; margin-bottom: 10px; letter-spacing: 1px;">⚔️ Rivalitatea Săptămânii</div>
          <div style="display: flex; align-items: center; justify-content: center; gap: 15px; position: relative; z-index: 2;">
            <div style="font-weight: bold; color: white;">{{ rivalry.user1.username if rivalry.tournament.type == 'solo' and rivalry.user1 else rivalry.team1.name if rivalry.team1 else 'TBD' }}</div>
            <div style="font-size: 18px; color: var(--text3); font-weight: 900; text-shadow: 0 0 10px rgba(255,0,85,0.5);">VS</div>
            <div style="font-weight: bold; color: white;">{{ rivalry.user2.username if rivalry.tournament.type == 'solo' and rivalry.user2 else rivalry.team2.name if rivalry.team2 else 'TBD' }}</div>
          </div>
          <div style="font-size: 10px; color: var(--text3); margin-top: 10px; font-family: 'JetBrains Mono', monospace;">{{ rivalry.tournament.game.upper() if rivalry.tournament else '' }} · Meci în așteptare</div>
      </div>
      {% endif %}
  </div>

  <!-- GAME TABS -->
  <div style="display:flex; justify-content:center; gap:10px; margin-bottom:30px; flex-wrap:wrap;">
    <button class="btn btn-secondary tab-btn" data-game="all" onclick="filterGame('all', this)" style="background:var(--grad); color:white;">Toate</button>
    {% for g in ['cs2','valorant','dota2','fc26','pubg','lol','apex','fortnite','efootball','efootball_mobile','pubg_mobile','clash_royale','rocket_league','brawl_stars'] %}
      <button class="btn btn-secondary tab-btn" data-game="{{ g }}" style="background:var(--bg3);" onclick="filterGame('{{ g }}', this)" aria-label="Filtrează după {{ g }}">{{ g.upper() }}</button>
    {% endfor %}
  </div>

  <!-- PODIUM SHOWCASE -->
  {% if users|length >= 3 %}
  <div class="podium-container" style="display: flex; justify-content: center; align-items: flex-end; gap: 15px; margin-bottom: 60px; margin-top: 50px;">
    <!-- Locul 2 -->
    <div style="text-align: center; width: 140px; transform: translateY(20px);">
      <div style="font-size: 24px; margin-bottom: 5px;">🥈</div>
      <div style="background: linear-gradient(180deg, rgba(192,192,192,0.15), rgba(0,0,0,0.5)); border-top: 2px solid silver; border-left: 1px solid rgba(192,192,192,0.1); border-right: 1px solid rgba(192,192,192,0.1); padding: 15px 10px; border-radius: 8px 8px 0 0; height: 130px; display: flex; flex-direction: column; align-items: center;">
         {% if users[1]['user'].avatar_file and users[1]['user'].avatar_file != 'default_user.png' %}
         <img src="{{ url_for('static', filename='profile_pics/' + users[1]['user'].avatar_file) }}" style="width:45px; height:45px; object-fit:cover; border-radius: 50%; border: 2px solid silver; margin-bottom: 8px;">
         {% else %}
         <div style="width:45px; height:45px; border-radius:50%; border:2px solid silver; background:var(--bg-dark); display:grid; place-items:center; margin-bottom:8px; color:silver; font-weight:900;">{{ users[1]['user'].username[0]|upper }}</div>
         {% endif %}
         <div style="font-weight: bold; font-size: 14px;">{{ users[1]['user'].username }}</div>
         <div style="font-size: 11px; color: var(--cyan); font-family: 'JetBrains Mono'; margin-top:auto;">{{ users[1]['elo'] }} ELO</div>
      </div>
    </div>
    
    <!-- Locul 1 -->
    <div style="text-align: center; width: 160px; position: relative; z-index: 10;">
      <div style="position: absolute; top: -35px; width: 100%; text-align: center; font-size: 32px; animation: pulse 2s infinite;">👑</div>
      <div style="background: linear-gradient(180deg, rgba(255,215,0,0.25), rgba(0,0,0,0.8)); border-top: 2px solid gold; border-left: 1px solid rgba(255,215,0,0.2); border-right: 1px solid rgba(255,215,0,0.2); padding: 20px 10px; border-radius: 8px 8px 0 0; height: 170px; display: flex; flex-direction: column; align-items: center; box-shadow: 0 -10px 30px rgba(255,215,0,0.15);">
         {% if users[0]['user'].avatar_file and users[0]['user'].avatar_file != 'default_user.png' %}
         <img src="{{ url_for('static', filename='profile_pics/' + users[0]['user'].avatar_file) }}" style="width:60px; height:60px; object-fit:cover; border-radius: 50%; border: 2px solid gold; margin-bottom: 10px; box-shadow: 0 0 15px rgba(255,215,0,0.4);">
         {% else %}
         <div style="width:60px; height:60px; border-radius:50%; border:2px solid gold; background:var(--bg-dark); display:grid; place-items:center; margin-bottom:10px; color:gold; font-weight:900;">{{ users[0]['user'].username[0]|upper }}</div>
         {% endif %}
         <div style="font-weight: 900; font-size: 17px; color: gold;">{{ users[0]['user'].username }}</div>
         <div style="font-size: 12px; color: var(--cyan); font-family: 'JetBrains Mono'; font-weight: bold; margin-top:5px;">{{ users[0]['elo'] }} ELO</div>
         <div style="font-size: 9px; background: red; color: white; padding: 2px 5px; border-radius: 3px; margin-top: auto; font-weight: bold; letter-spacing:1px; box-shadow:0 0 5px red;">MOST WANTED</div>
      </div>
    </div>

    <!-- Locul 3 -->
    <div style="text-align: center; width: 140px; transform: translateY(40px);">
      <div style="font-size: 24px; margin-bottom: 5px;">🥉</div>
      <div style="background: linear-gradient(180deg, rgba(205,127,50,0.15), rgba(0,0,0,0.5)); border-top: 2px solid #cd7f32; border-left: 1px solid rgba(205,127,50,0.1); border-right: 1px solid rgba(205,127,50,0.1); padding: 15px 10px; border-radius: 8px 8px 0 0; height: 110px; display: flex; flex-direction: column; align-items: center;">
         {% if users[2]['user'].avatar_file and users[2]['user'].avatar_file != 'default_user.png' %}
         <img src="{{ url_for('static', filename='profile_pics/' + users[2]['user'].avatar_file) }}" style="width:40px; height:40px; object-fit:cover; border-radius: 50%; border: 2px solid #cd7f32; margin-bottom: 8px;">
         {% else %}
         <div style="width:40px; height:40px; border-radius:50%; border:2px solid #cd7f32; background:var(--bg-dark); display:grid; place-items:center; margin-bottom:8px; color:#cd7f32; font-weight:900;">{{ users[2]['user'].username[0]|upper }}</div>
         {% endif %}
         <div style="font-weight: bold; font-size: 14px;">{{ users[2]['user'].username }}</div>
         <div style="font-size: 11px; color: var(--cyan); font-family: 'JetBrains Mono'; margin-top:auto;">{{ users[2]['elo'] }} ELO</div>
      </div>
    </div>
  </div>
  {% endif %}

  <!-- BARA DE CAUTARE SI BUTON LOCUL MEU -->
  <div style="display: flex; justify-content: center; gap: 15px; margin-bottom: 30px; flex-wrap: wrap;">
    <div style="position: relative; width: 100%; max-width: 400px; flex: 1;">
      <span style="position: absolute; left: 15px; top: 50%; transform: translateY(-50%); color: var(--text3);"><i class="fa-solid fa-magnifying-glass"></i></span>
      <input type="text" id="search-input" placeholder="Caută jucător sau echipă..." 
             style="width: 100%; padding: 12px 15px 12px 45px; border-radius: var(--r-md); border: 1px solid var(--border-glow); background: var(--bg3); color: white; font-size: 14px; outline: none; transition: var(--t);">
    </div>
    {% if current_user.is_authenticated %}
    <button class="btn btn-secondary" onclick="scrollToMe()" style="background: var(--grad); color: white; border-radius: var(--r-md); padding: 0 20px; font-weight: bold; border: none; cursor: pointer; transition: var(--t);" aria-label="Mergi la locul meu în clasament"><i class="fa-solid fa-location-dot"></i> Locul Meu</button>
    {% endif %}
  </div>

  <div style="margin-bottom:80px; display: flex; flex-direction: column; gap: 40px;">
    <!-- TEAMS -->
    <div class="card">
      <h2 class="card-title" style="margin-bottom:20px"><i class="fa-solid fa-shield-halved"></i> Top Echipe</h2>
      {% if teams %}
        <div class="grid-3 leaderboard-rows" style="gap:10px">
          {% for tdata in teams[:20] %}
          {% set team = tdata.team %}
          <div class="team-row {% if loop.index <= 3 %}animate-pulse{% endif %}" data-game="{{ team.game }}" style="display:flex;align-items:center;gap:14px;padding:14px 16px; position:relative;
                 background:{% if loop.index == 1 %}linear-gradient(90deg, rgba(255,215,0,0.15), var(--bg3)){% elif loop.index == 2 %}linear-gradient(90deg, rgba(192,192,192,0.15), var(--bg3)){% elif loop.index == 3 %}linear-gradient(90deg, rgba(205,127,50,0.15), var(--bg3)){% else %}var(--bg3){% endif %};
                 border:{% if loop.index == 1 %}1px solid rgba(255,215,0,0.3){% elif loop.index == 2 %}1px solid rgba(192,192,192,0.3){% elif loop.index == 3 %}1px solid rgba(205,127,50,0.3){% else %}none{% endif %};
                 border-radius:var(--r-md); transition: var(--t);">
            
            {% if tdata.streak > 2 %}
            <div style="position: absolute; top: -2px; left: -2px; right: -2px; bottom: -2px; border: 2px solid #FF5500; border-radius: inherit; animation: pulse 1.5s infinite; pointer-events: none; z-index: 0;"></div>
            {% endif %}

            <div style="font-weight:bold; color:var(--text2); width:45px; display:flex; flex-direction:column; align-items:center; gap:2px; font-size: 13px; z-index:1;">
              <div>
                {{ loop.index }}
                <span style="color: #FFAA00; font-weight: 900;" title="Staționar">→</span>
              </div>
              {% if tdata.streak > 2 %}
                <span style="color: #FF5500; font-weight: 900; font-size:10px;" title="Win Streak!"><i class="fa-solid fa-fire"></i> {{ tdata.streak }}</span>
              {% endif %}
            </div>
            <div style="flex:1; z-index:1;">
              <a href="{{ url_for('teams.detail', id=team.id) }}" style="color: white; text-decoration: none; display: block;">
                <div style="font-weight:700;font-size:15px; color: white; margin-bottom:4px;">{{ team.name }}</div>
                <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
                  <span style="font-size:10px;color:var(--text3)">[{{ team.tag }}]</span>
                  <span style="background:rgba(0,229,255,0.15); padding:2px 8px; border-radius:3px; font-size:10px; color:var(--cyan); font-weight:700;">{{ team.game.upper() }}</span>
                  <!-- Division ELO logic -->
                  {% set elo = tdata.elo %}
                  {% if elo >= 1600 %}<span class="badge" style="background: linear-gradient(135deg, #FFD700, #FFAA00); color: #000; font-size:9px;">GRANDMASTER</span>
                  {% elif elo >= 1400 %}<span class="badge" style="background: linear-gradient(135deg, #E5E4E2, #BCC6CC); color: #000; font-size:9px;">MASTER</span>
                  {% elif elo >= 1200 %}<span class="badge" style="background: linear-gradient(135deg, #B9F2FF, #00C5FF); color: #000; font-size:9px;">DIAMOND</span>
                  {% elif elo >= 1100 %}<span class="badge" style="background: #2E8B57; color: white; font-size:9px;">PLATINUM</span>
                  {% else %}<span class="badge" style="background: #CD7F32; color: white; font-size:9px;">BRONZE</span>{% endif %}
                </div>
              </a>
            </div>
            <div style="text-align:right; z-index:1;">
              <div style="font-family:'JetBrains Mono',monospace; color:var(--cyan); font-weight:bold; font-size:16px;">{{ tdata.elo }} ELO</div>
              <div style="font-size:10px; color:var(--text3);"><i class="fa-solid fa-trophy"></i> {{ tdata.trophies }} | W {{ tdata.wins }} | L {{ tdata.losses }}</div>
            </div>
          </div>
          {% endfor %}
        </div>
        {% if teams|length > 20 %}
        <div style="text-align:center; margin-top:20px;">
          <button id="loadMoreTeams" class="btn btn-ghost" style="border:1px solid var(--border-glow); color:var(--cyan);" onclick="loadMoreTeams()" aria-label="Încarcă mai multe echipe">Încarcă mai multe echipe</button>
        </div>
        {% endif %}
      {% else %}
        <p style="color:var(--text3)">Nicio echipă înregistrată.</p>
      {% endif %}
    </div>

    <!-- USERS -->
    <div class="card">
      <h2 class="card-title" style="margin-bottom:20px"><i class="fa-solid fa-users"></i> Jucători</h2>
      {% if users %}
        <div class="grid-3 leaderboard-rows" style="gap:10px">
          {% for udata in users[:20] %}
          {% set u = udata['user'] %}
          <a href="{{ url_for('main.profile', username=u.username) }}"
             class="user-row user-preview {% if loop.index <= 3 %}animate-pulse{% endif %}" data-games="{{ u.played_games }}"
             data-username="{{ u.username }}" data-level="{{ u.level }}" 
             data-avatar="{{ url_for('static', filename='profile_pics/' + u.avatar_file) if u.avatar_file and u.avatar_file != 'default_user.png' else '' }}"
             style="display:flex;align-items:center;gap:14px;padding:12px 16px; position:relative;
                    background:{% if loop.index == 1 %}linear-gradient(90deg, rgba(255,215,0,0.15), var(--bg3)){% elif loop.index == 2 %}linear-gradient(90deg, rgba(192,192,192,0.15), var(--bg3)){% elif loop.index == 3 %}linear-gradient(90deg, rgba(205,127,50,0.15), var(--bg3)){% else %}var(--bg3){% endif %};
                    border:{% if loop.index == 1 %}1px solid rgba(255,215,0,0.3){% elif loop.index == 2 %}1px solid rgba(192,192,192,0.3){% elif loop.index == 3 %}1px solid rgba(205,127,50,0.3){% else %}none{% endif %};
                    border-radius:var(--r-md);transition:var(--t); text-decoration:none;"
             onmouseover="this.style.filter='brightness(1.2)'"
             onmouseout="this.style.filter='brightness(1)'">
            
            {% if udata.streak > 2 %}
            <div style="position: absolute; top: -2px; left: -2px; right: -2px; bottom: -2px; border: 2px solid #FF5500; border-radius: inherit; animation: pulse 1.5s infinite; pointer-events: none; z-index: 0;"></div>
            {% endif %}
            
            <div style="font-weight:bold; color:var(--text2); width:40px; display:flex; flex-direction:column; align-items:center; gap:2px; z-index:1;">
              <div>
                {{ loop.index }}
                <span style="color: #FFAA00; font-weight: 900;" title="Staționar">→</span>
              </div>
              {% if udata.streak > 2 %}
                <span style="color: #FF5500; font-weight: 900; font-size:10px;" title="On Fire!"><i class="fa-solid fa-fire"></i> {{ udata.streak }}</span>
              {% endif %}
            </div>
            
            {% if u.avatar_file and u.avatar_file != 'default_user.png' %}
              <img src="{{ url_for('static', filename='profile_pics/' + u.avatar_file) }}" style="width:36px;height:36px;object-fit:cover;flex-shrink:0;border-radius:6px; z-index:1;">
              {% else %}
              <div style="width:36px;height:36px;background:var(--bg-dark);display:grid;place-items:center;font-weight:900;font-size:16px;flex-shrink:0;border-radius:6px;color:#aaa; z-index:1;">
                {{ u.username[0]|upper }}
              </div>
              {% endif %}
            <div style="flex:1; z-index:1;">
              <div style="font-weight:700;font-size:15px; color:white; display: flex; align-items: center; gap: 6px; margin-bottom:6px;">
                {{ u.username }}
                <!-- Tier Badge by ELO -->
                {% set elo = udata.elo %}
                {% if elo >= 1600 %}<span class="badge" style="background: linear-gradient(135deg, #FFD700, #FFAA00); color: #000; font-size: 9px; font-weight: 800; padding: 2px 6px;">GRANDMASTER</span>
                {% elif elo >= 1400 %}<span class="badge" style="background: linear-gradient(135deg, #E5E4E2, #BCC6CC); color: #000; font-size: 9px; font-weight: 800; padding: 2px 6px;">MASTER</span>
                {% elif elo >= 1200 %}<span class="badge" style="background: linear-gradient(135deg, #B9F2FF, #00C5FF); color: #000; font-size: 9px; font-weight: 800; padding: 2px 6px;">DIAMOND</span>
                {% elif elo >= 1100 %}<span class="badge" style="background: #2E8B57; color: white; font-size: 9px; font-weight: 800; padding: 2px 6px;">PLATINUM</span>
                {% else %}<span class="badge" style="background: #CD7F32; color: white; font-size: 9px; font-weight: 800; padding: 2px 6px;">BRONZE</span>{% endif %}
              </div>
              <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center; margin-bottom:4px;">
                {% if u.console %}<span style="background:rgba(0,100,200,0.2); padding:2px 6px; border-radius:3px; font-size:9px; color:#00d4ff; font-weight:700;">{{ u.console }}</span>{% endif %}
                {% if u.favorite_game %}<span style="background:rgba(255,100,0,0.2); padding:2px 6px; border-radius:3px; font-size:9px; color:#ff6600; font-weight:700;">{{ u.favorite_game.upper() }}</span>{% endif %}
                {% if u.city %}<span style="background:rgba(255,255,255,0.1); padding:2px 6px; border-radius:3px; font-size:9px; color:#ccc; font-weight:700;"><i class="fa-solid fa-location-dot"></i> {{ u.city }}</span>{% endif %}
              </div>
            </div>
            
            <div style="text-align:right; z-index:1;">
              <div style="font-family:'JetBrains Mono',monospace; color:var(--cyan); font-weight:bold; font-size:16px;">{{ udata.elo }} ELO</div>
              <div style="font-size:10px; color:var(--text3);"><i class="fa-solid fa-trophy"></i> {{ udata['trophies'] }} | W {{ udata['wins'] }} | L {{ udata['losses'] }}</div>
            </div>
          </a>
          {% endfor %}
        </div>
        {% if users|length > 20 %}
        <div style="text-align:center; margin-top:20px;">
          <button id="loadMoreUsers" class="btn btn-ghost" style="border:1px solid var(--border-glow); color:var(--cyan);" onclick="loadMoreUsers()" aria-label="Încarcă mai mulți jucători">Încarcă mai mulți jucători</button>
        </div>
        {% endif %}
      {% else %}
        <p style="color:var(--text3)">Niciun utilizator înregistrat.</p>
      {% endif %}
    </div>
  </div>
</div>

<script>
let currentGame = 'all';
let searchQuery = '';
let teamsPage = 1;
let usersPage = 1;

// Load initial URL state
function loadURLState() {
  const params = new URLSearchParams(window.location.search);
  const game = params.get('game');
  const search = params.get('search');
  
  if (game) {
    currentGame = game;
    const btn = document.querySelector(`[data-game="${game}"]`);
    if (btn) filterGame(game, btn);
  }
  
  if (search) {
    searchQuery = search;
    document.getElementById('search-input').value = search;
    updateFilters();
  }
}

// Update URL without reload
function updateURLState() {
  const params = new URLSearchParams();
  if (currentGame !== 'all') params.set('game', currentGame);
  if (searchQuery) params.set('search', searchQuery);
  
  const newURL = params.toString() ? `?${params.toString()}` : window.location.pathname;
  window.history.replaceState({}, '', newURL);
}

function updateFilters() {
  // Filter teams
  document.querySelectorAll('.team-row').forEach(row => {
    const gameMatch = (currentGame === 'all' || row.dataset.game === currentGame);
    
    // Find team name and tag
    const nameEl = row.querySelector('div[style*="font-weight:700"]');
    const tagEl = row.querySelector('div[style*="font-size:12px"]');
    
    const teamName = nameEl ? nameEl.textContent.toLowerCase() : '';
    const teamTag = tagEl ? tagEl.textContent.toLowerCase() : '';
    
    const searchMatch = teamName.includes(searchQuery) || teamTag.includes(searchQuery);
    
    if (gameMatch && searchMatch) {
      row.style.display = 'flex';
    } else {
      row.style.display = 'none';
    }
  });

  // Filter users
  document.querySelectorAll('.user-row').forEach(row => {
    const games = row.dataset.games.split(',');
    const gameMatch = (currentGame === 'all' || games.includes(currentGame));
    
    const username = row.dataset.username ? row.dataset.username.toLowerCase() : '';
    const searchMatch = username.includes(searchQuery);
    
    if (gameMatch && searchMatch) {
      row.style.display = 'flex';
    } else {
      row.style.display = 'none';
    }
  });
}

function filterGame(game, btn) {
  // Update active button
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.style.background = 'var(--bg3)';
    b.style.color = 'var(--text-secondary)';
  });
  btn.style.background = 'var(--grad)';
  btn.style.color = 'white';

  currentGame = game;
  updateFilters();
  updateURLState();
}

function loadMoreTeams() {
  teamsPage++;
  
  fetch(`/leaderboard/teams?page=${teamsPage}`)
    .then(response => {
      if (!response.ok) throw new Error('Network error');
      return response.text();
    })
    .then(html => {
      // Find the grid-3 container and append rows
      const grid = document.querySelector('.leaderboard-rows');
      if (grid) {
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = html;
        const newRows = tempDiv.querySelectorAll('.team-row');
        newRows.forEach(row => grid.appendChild(row));
        
        // Scroll to the newly loaded rows
        if (newRows.length > 0) {
          newRows[0].scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }
    })
    .catch(error => {
      console.error('Error loading more teams:', error);
      alert('Eroare la încărcarea mai multor echipe. Încercați din nou.');
      teamsPage--; // Revert page increment on error
    });
}

function loadMoreUsers() {
  usersPage++;
  
  fetch(`/leaderboard/users?page=${usersPage}`)
    .then(response => {
      if (!response.ok) throw new Error('Network error');
      return response.text();
    })
    .then(html => {
      // Find the grid-3 container and append rows (last one for users)
      const grids = document.querySelectorAll('.leaderboard-rows');
      const usersGrid = grids[grids.length - 1]; // Last grid is users
      if (usersGrid) {
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = html;
        const newRows = tempDiv.querySelectorAll('.user-row');
        newRows.forEach(row => usersGrid.appendChild(row));
        
        // Scroll to the newly loaded rows
        if (newRows.length > 0) {
          newRows[0].scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }
    })
    .catch(error => {
      console.error('Error loading more users:', error);
      alert('Eroare la încărcarea mai multor jucători. Încercați din nou.');
      usersPage--; // Revert page increment on error
    });
}

document.getElementById('search-input').addEventListener('input', function(e) {
  searchQuery = e.target.value.toLowerCase();
  updateFilters();
  updateURLState();
});

// Load state on page load
window.addEventListener('DOMContentLoaded', loadURLState);

// Add focus effect to search bar
const searchInput = document.getElementById('search-input');
searchInput.addEventListener('focus', () => {
  searchInput.style.borderColor = 'var(--cyan)';
  searchInput.style.boxShadow = '0 0 10px var(--border-glow)';
});
searchInput.addEventListener('blur', () => {
  searchInput.style.borderColor = 'var(--border-glow)';
  searchInput.style.boxShadow = 'none';
});

const currentUsername = "{{ current_user.username if current_user.is_authenticated else '' }}";

function scrollToMe() {
  if (!currentUsername) {
    alert("Trebuie să fii logat pentru a folosi această funcție!");
    return;
  }
  const row = document.querySelector(`.user-row[data-username="${currentUsername}"]`);
  if (row) {
    // Reset filters to show all
    currentGame = 'all';
    searchQuery = '';
    document.getElementById('search-input').value = '';
    
    // Reset active buttons
    document.querySelectorAll('.tab-btn').forEach(b => {
      b.style.background = 'var(--bg3)';
      b.style.color = 'var(--text-secondary)';
    });
    
    // Set "Toate" button as active
    const allBtn = document.querySelector('.tab-btn[onclick*="all"]');
    if (allBtn) {
      allBtn.style.background = 'var(--grad)';
      allBtn.style.color = 'white';
    }
    
    updateFilters();
    
    setTimeout(() => {
      row.scrollIntoView({ behavior: 'smooth', block: 'center' });
      
      // Highlight effect
      const originalBg = row.style.background;
      row.style.background = 'var(--cyan)';
      const nameEl = row.querySelector('div[style*="font-weight:700"]');
      const originalColor = nameEl ? nameEl.style.color : '';
      if (nameEl) nameEl.style.color = 'black';
      
      setTimeout(() => {
        row.style.background = originalBg;
        if (nameEl) nameEl.style.color = originalColor;
      }, 2000);
    }, 100);
  } else {
    // Dacă nu e pe prima pagină, s-ar putea să trebuiască să încărcăm mai mulți
    if (confirm("Nu ești pe prima pagină. Vrei să încarci mai mulți jucători până te găsim?")) {
      loadMoreUsers();
      setTimeout(scrollToMe, 1000);
    }
  }
}
</script>
{% endblock %}
"""

with open(r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\leaderboard.html', 'w', encoding='utf-8') as f:
    f.write(leaderboard_html)

users_fragment_html = """{% for udata in users %}
{% set u = udata['user'] %}
<a href="{{ url_for('main.profile', username=u.username) }}"
   class="user-row user-preview {% if loop.index0 + 1 + start_idx <= 3 %}animate-pulse{% endif %}" data-games="{{ u.played_games }}"
   data-username="{{ u.username }}" data-level="{{ u.level }}" 
   data-avatar="{{ url_for('static', filename='profile_pics/' + u.avatar_file) if u.avatar_file and u.avatar_file != 'default_user.png' else '' }}"
   style="display:flex;align-items:center;gap:14px;padding:12px 16px; position:relative;
          background:{% if loop.index0 + 1 + start_idx == 1 %}linear-gradient(90deg, rgba(255,215,0,0.15), var(--bg3)){% elif loop.index0 + 1 + start_idx == 2 %}linear-gradient(90deg, rgba(192,192,192,0.15), var(--bg3)){% elif loop.index0 + 1 + start_idx == 3 %}linear-gradient(90deg, rgba(205,127,50,0.15), var(--bg3)){% else %}var(--bg3){% endif %};
          border:{% if loop.index0 + 1 + start_idx == 1 %}1px solid rgba(255,215,0,0.3){% elif loop.index0 + 1 + start_idx == 2 %}1px solid rgba(192,192,192,0.3){% elif loop.index0 + 1 + start_idx == 3 %}1px solid rgba(205,127,50,0.3){% else %}none{% endif %};
          border-radius:var(--r-md);transition:var(--t); text-decoration:none;"
   onmouseover="this.style.filter='brightness(1.2)'"
   onmouseout="this.style.filter='brightness(1)'">
  
  {% if udata.streak > 2 %}
  <div style="position: absolute; top: -2px; left: -2px; right: -2px; bottom: -2px; border: 2px solid #FF5500; border-radius: inherit; animation: pulse 1.5s infinite; pointer-events: none; z-index: 0;"></div>
  {% endif %}
  
  <div style="font-weight:bold; color:var(--text2); width:40px; display:flex; flex-direction:column; align-items:center; gap:2px; z-index:1;">
    <div>
      {{ loop.index0 + 1 + start_idx }}
      <span style="color: #FFAA00; font-weight: 900;" title="Staționar">→</span>
    </div>
    {% if udata.streak > 2 %}
      <span style="color: #FF5500; font-weight: 900; font-size:10px;" title="On Fire!"><i class="fa-solid fa-fire"></i> {{ udata.streak }}</span>
    {% endif %}
  </div>
  
  {% if u.avatar_file and u.avatar_file != 'default_user.png' %}
    <img src="{{ url_for('static', filename='profile_pics/' + u.avatar_file) }}" style="width:36px;height:36px;object-fit:cover;flex-shrink:0;border-radius:6px; z-index:1;">
    {% else %}
    <div style="width:36px;height:36px;background:var(--bg-dark);display:grid;place-items:center;font-weight:900;font-size:16px;flex-shrink:0;border-radius:6px;color:#aaa; z-index:1;">
      {{ u.username[0]|upper }}
    </div>
    {% endif %}
  <div style="flex:1; z-index:1;">
    <div style="font-weight:700;font-size:15px; color:white; display: flex; align-items: center; gap: 6px; margin-bottom:6px;">
      {{ u.username }}
      <!-- Tier Badge by ELO -->
      {% set elo = udata.elo %}
      {% if elo >= 1600 %}<span class="badge" style="background: linear-gradient(135deg, #FFD700, #FFAA00); color: #000; font-size: 9px; font-weight: 800; padding: 2px 6px;">GRANDMASTER</span>
      {% elif elo >= 1400 %}<span class="badge" style="background: linear-gradient(135deg, #E5E4E2, #BCC6CC); color: #000; font-size: 9px; font-weight: 800; padding: 2px 6px;">MASTER</span>
      {% elif elo >= 1200 %}<span class="badge" style="background: linear-gradient(135deg, #B9F2FF, #00C5FF); color: #000; font-size: 9px; font-weight: 800; padding: 2px 6px;">DIAMOND</span>
      {% elif elo >= 1100 %}<span class="badge" style="background: #2E8B57; color: white; font-size: 9px; font-weight: 800; padding: 2px 6px;">PLATINUM</span>
      {% else %}<span class="badge" style="background: #CD7F32; color: white; font-size: 9px; font-weight: 800; padding: 2px 6px;">BRONZE</span>{% endif %}
    </div>
    <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center; margin-bottom:4px;">
      {% if u.console %}<span style="background:rgba(0,100,200,0.2); padding:2px 6px; border-radius:3px; font-size:9px; color:#00d4ff; font-weight:700;">{{ u.console }}</span>{% endif %}
      {% if u.favorite_game %}<span style="background:rgba(255,100,0,0.2); padding:2px 6px; border-radius:3px; font-size:9px; color:#ff6600; font-weight:700;">{{ u.favorite_game.upper() }}</span>{% endif %}
      {% if u.city %}<span style="background:rgba(255,255,255,0.1); padding:2px 6px; border-radius:3px; font-size:9px; color:#ccc; font-weight:700;"><i class="fa-solid fa-location-dot"></i> {{ u.city }}</span>{% endif %}
    </div>
  </div>
  
  <div style="text-align:right; z-index:1;">
    <div style="font-family:'JetBrains Mono',monospace; color:var(--cyan); font-weight:bold; font-size:16px;">{{ udata.elo }} ELO</div>
    <div style="font-size:10px; color:var(--text3);"><i class="fa-solid fa-trophy"></i> {{ udata['trophies'] }} | W {{ udata['wins'] }} | L {{ udata['losses'] }}</div>
  </div>
</a>
{% endfor %}
"""

with open(r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\leaderboard_users_fragment.html', 'w', encoding='utf-8') as f:
    f.write(users_fragment_html)


teams_fragment_html = """{% for tdata in teams %}
{% set team = tdata.team %}
<div class="team-row {% if loop.index0 + 1 + start_idx <= 3 %}animate-pulse{% endif %}" data-game="{{ team.game }}" style="display:flex;align-items:center;gap:14px;padding:14px 16px; position:relative;
       background:{% if loop.index0 + 1 + start_idx == 1 %}linear-gradient(90deg, rgba(255,215,0,0.15), var(--bg3)){% elif loop.index0 + 1 + start_idx == 2 %}linear-gradient(90deg, rgba(192,192,192,0.15), var(--bg3)){% elif loop.index0 + 1 + start_idx == 3 %}linear-gradient(90deg, rgba(205,127,50,0.15), var(--bg3)){% else %}var(--bg3){% endif %};
       border:{% if loop.index0 + 1 + start_idx == 1 %}1px solid rgba(255,215,0,0.3){% elif loop.index0 + 1 + start_idx == 2 %}1px solid rgba(192,192,192,0.3){% elif loop.index0 + 1 + start_idx == 3 %}1px solid rgba(205,127,50,0.3){% else %}none{% endif %};
       border-radius:var(--r-md); transition: var(--t);">
  
  {% if tdata.streak > 2 %}
  <div style="position: absolute; top: -2px; left: -2px; right: -2px; bottom: -2px; border: 2px solid #FF5500; border-radius: inherit; animation: pulse 1.5s infinite; pointer-events: none; z-index: 0;"></div>
  {% endif %}

  <div style="font-weight:bold; color:var(--text2); width:45px; display:flex; flex-direction:column; align-items:center; gap:2px; font-size: 13px; z-index:1;">
    <div>
      {{ loop.index0 + 1 + start_idx }}
      <span style="color: #FFAA00; font-weight: 900;" title="Staționar">→</span>
    </div>
    {% if tdata.streak > 2 %}
      <span style="color: #FF5500; font-weight: 900; font-size:10px;" title="Win Streak!"><i class="fa-solid fa-fire"></i> {{ tdata.streak }}</span>
    {% endif %}
  </div>
  <div style="flex:1; z-index:1;">
    <a href="{{ url_for('teams.detail', id=team.id) }}" style="color: white; text-decoration: none; display: block;">
      <div style="font-weight:700;font-size:15px; color: white; margin-bottom:4px;">{{ team.name }}</div>
      <div style="display:flex; gap:6px; flex-wrap:wrap; align-items:center;">
        <span style="font-size:10px;color:var(--text3)">[{{ team.tag }}]</span>
        <span style="background:rgba(0,229,255,0.15); padding:2px 8px; border-radius:3px; font-size:10px; color:var(--cyan); font-weight:700;">{{ team.game.upper() }}</span>
        <!-- Division ELO logic -->
        {% set elo = tdata.elo %}
        {% if elo >= 1600 %}<span class="badge" style="background: linear-gradient(135deg, #FFD700, #FFAA00); color: #000; font-size:9px;">GRANDMASTER</span>
        {% elif elo >= 1400 %}<span class="badge" style="background: linear-gradient(135deg, #E5E4E2, #BCC6CC); color: #000; font-size:9px;">MASTER</span>
        {% elif elo >= 1200 %}<span class="badge" style="background: linear-gradient(135deg, #B9F2FF, #00C5FF); color: #000; font-size:9px;">DIAMOND</span>
        {% elif elo >= 1100 %}<span class="badge" style="background: #2E8B57; color: white; font-size:9px;">PLATINUM</span>
        {% else %}<span class="badge" style="background: #CD7F32; color: white; font-size:9px;">BRONZE</span>{% endif %}
      </div>
    </a>
  </div>
  <div style="text-align:right; z-index:1;">
    <div style="font-family:'JetBrains Mono',monospace; color:var(--cyan); font-weight:bold; font-size:16px;">{{ tdata.elo }} ELO</div>
    <div style="font-size:10px; color:var(--text3);"><i class="fa-solid fa-trophy"></i> {{ tdata.trophies }} | W {{ tdata.wins }} | L {{ tdata.losses }}</div>
  </div>
</div>
{% endfor %}
"""

with open(r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\leaderboard_teams_fragment.html', 'w', encoding='utf-8') as f:
    f.write(teams_fragment_html)
