import os

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\detail.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add "Clasament BR" tab button
br_tab_btn = """
    {% if tournament.format == 'battle_royale' %}
    <button onclick="switchTab('br_leaderboard', this)" class="tab-btn" style="background: none; border: none; color: #888; font-weight: 600; cursor: pointer; font-size: 14px; text-transform: uppercase; padding: 12px 20px; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all 0.3s ease;">Clasament BR</button>
    {% endif %}
"""

if 'switchTab(\'br_leaderboard\'' not in content:
    content = content.replace(
        '<button onclick="switchTab(\'bracket\', this)"',
        br_tab_btn + '\n    <button onclick="switchTab(\'bracket\', this)"'
    )

# 2. Hide bracket button if battle_royale
bracket_btn_old = """<button onclick="switchTab('bracket', this)" class="tab-btn" style="background: none; border: none; color: #888; font-weight: 600; cursor: pointer; font-size: 14px; text-transform: uppercase; padding: 12px 20px; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all 0.3s ease;">Bracket</button>"""
bracket_btn_new = """{% if tournament.format != 'battle_royale' %}
    <button onclick="switchTab('bracket', this)" class="tab-btn" style="background: none; border: none; color: #888; font-weight: 600; cursor: pointer; font-size: 14px; text-transform: uppercase; padding: 12px 20px; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all 0.3s ease;">Bracket</button>
    {% endif %}"""
content = content.replace(bracket_btn_old, bracket_btn_new)


# 3. Add BR Leaderboard Content
br_content = """
  <!-- TAB CONTENT: BR LEADERBOARD -->
  {% if tournament.format == 'battle_royale' %}
  <div id="tab-br_leaderboard" class="tab-content" style="display: none;">
    <div class="card" style="margin-bottom: 20px;">
        <h2 class="card-title" style="margin-bottom: 20px;"><i class="fa-solid fa-ranking-star"></i> Clasament Global S.U.P.E.R.</h2>
        <div style="overflow-x: auto;">
            <table style="width: 100%; border-collapse: collapse; color: white;">
                <thead>
                    <tr style="border-bottom: 2px solid var(--border); text-transform: uppercase; font-size: 12px; color: #888;">
                        <th style="padding: 10px; text-align: center;">#</th>
                        <th style="padding: 10px; text-align: left;">Echipă / Jucător</th>
                        <th style="padding: 10px; text-align: center;">Meciuri</th>
                        <th style="padding: 10px; text-align: center;">Kills</th>
                        <th style="padding: 10px; text-align: center;">WWCD</th>
                        <th style="padding: 10px; text-align: center;">Pct. Loc</th>
                        <th style="padding: 10px; text-align: center; color: var(--green);">Total</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in br_standings %}
                    <tr style="border-bottom: 1px solid rgba(255,255,255,0.05); background: {% if loop.index <= 8 %}rgba(0,255,102,0.05){% else %}transparent{% endif %};">
                        <td style="padding: 15px 10px; text-align: center; font-weight: bold; color: {% if loop.index == 1 %}#ffd700{% elif loop.index == 2 %}silver{% elif loop.index == 3 %}#cd7f32{% else %}#888{% endif %};">{{ loop.index }}</td>
                        <td style="padding: 15px 10px;">
                            {% if row.team %}
                                <a href="{{ url_for('teams.detail', id=row.team.id) }}" style="color: white; text-decoration: none; font-weight: bold; display: flex; align-items: center; gap: 10px;">
                                    <img src="{{ url_for('static', filename='team_pics/' + (row.team.logo_file if row.team.logo_file != 'default_team.png' else 'default_team.png')) }}" style="width: 24px; height: 24px; border-radius: 4px; object-fit: cover;">
                                    {{ row.team.name }}
                                </a>
                            {% elif row.user %}
                                <a href="{{ url_for('main.profile', username=row.user.username) }}" style="color: white; text-decoration: none; font-weight: bold; display: flex; align-items: center; gap: 10px;">
                                    <img src="{{ url_for('static', filename='profile_pics/' + (row.user.avatar_file if row.user.avatar_file != 'default_user.png' else 'default_user.png')) }}" style="width: 24px; height: 24px; border-radius: 50%; object-fit: cover;">
                                    {{ row.user.username }}
                                </a>
                            {% endif %}
                        </td>
                        <td style="padding: 15px 10px; text-align: center;">{{ row.matches_played }}</td>
                        <td style="padding: 15px 10px; text-align: center;">{{ row.kills }}</td>
                        <td style="padding: 15px 10px; text-align: center; font-weight: bold; color: #ffd700;">{{ row.wwcd }}</td>
                        <td style="padding: 15px 10px; text-align: center; color: var(--purple-l);">{{ row.placement_points }}</td>
                        <td style="padding: 15px 10px; text-align: center; font-weight: 900; color: var(--green); font-size: 16px;">{{ row.total_points }}</td>
                    </tr>
                    {% endfor %}
                    {% if not br_standings %}
                    <tr>
                        <td colspan="7" style="padding: 20px; text-align: center; color: #888;">Niciun meci jucat încă.</td>
                    </tr>
                    {% endif %}
                </tbody>
            </table>
        </div>
    </div>
    
    <div class="card">
        <h2 class="card-title" style="margin-bottom: 20px;"><i class="fa-solid fa-list"></i> Lista Meciurilor</h2>
        <div style="display: grid; gap: 15px;">
            {% for m in tournament.br_matches %}
            <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); padding: 15px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-weight: bold; color: white;">Meciul #{{ m.match_number }} <span style="color: var(--cyan); font-size: 12px; font-weight: normal; margin-left: 10px;">{{ m.stage.upper() }} | Harta: {{ m.map_name }}</span></div>
                    <div style="font-size: 12px; color: #888; margin-top: 5px;">
                        {% if m.status == 'finished' %}
                            <span style="color: var(--green);"><i class="fa-solid fa-check"></i> Finalizat</span>
                        {% elif m.status == 'live' %}
                            <span style="color: var(--red);"><i class="fa-solid fa-circle"></i> LIVE</span>
                        {% else %}
                            <i class="fa-solid fa-hourglass"></i> În așteptare
                        {% endif %}
                    </div>
                </div>
                <a href="{{ url_for('tournaments.br_match_detail', mid=m.id) }}" class="btn btn-primary btn-sm">Vezi Detalii / Scoruri</a>
            </div>
            {% endfor %}
            {% if not tournament.br_matches.count() %}
                <p style="color: #666; font-size: 14px;">Meciurile vor apărea aici după ce administratorul apasă Start Turneu.</p>
            {% endif %}
        </div>
    </div>
  </div>
  {% endif %}
"""

if 'id="tab-br_leaderboard"' not in content:
    content = content.replace(
        '<!-- TAB CONTENT: BRACKET -->',
        br_content + '\n  <!-- TAB CONTENT: BRACKET -->\n  {% if tournament.format != \'battle_royale\' %}'
    )
    content = content.replace(
        '<!-- TAB CONTENT: CHAT -->',
        '{% endif %}\n  <!-- TAB CONTENT: CHAT -->'
    )

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("detail.html patched for BR Leaderboard!")
