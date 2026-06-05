import re

def patch():
    with open('app/templates/tournaments/bracket.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Replace the button
    btn_pattern = r"onclick=\"event\.stopPropagation\(\); openModal\(\{\{ match\.id \}\},\s*'\{\{ match\.team1\.name if match\.team1 else \"TBD\" \}\}',\s*'\{\{ match\.team2\.name if match\.team2 else \"BYE\" \}\}',\s*\{\{ match\.team1_id or 0 \}\}, \{\{ match\.team2_id or 0 \}\}\)\""
    
    btn_replacement = """onclick="event.stopPropagation(); openModal({{ match.id }},
                        '{% if match.tournament.type == \\'solo\\' %}{{ match.user1.username if match.user1 else \\'TBD\\' }}{% else %}{{ match.team1.name if match.team1 else \\'TBD\\' }}{% endif %}',
                        '{% if match.tournament.type == \\'solo\\' %}{{ match.user2.username if match.user2 else \\'BYE\\' }}{% else %}{{ match.team2.name if match.team2 else \\'BYE\\' }}{% endif %}',
                        {% if match.tournament.type == \\'solo\\' %}{{ match.user1_id or 0 }}{% else %}{{ match.team1_id or 0 }}{% endif %},
                        {% if match.tournament.type == \\'solo\\' %}{{ match.user2_id or 0 }}{% else %}{{ match.team2_id or 0 }}{% endif %},
                        {{ tournament.best_of or 1 }},
                        '{{ match.games_data|default(\"[]\", true)|safe }}')" """
    
    content = re.sub(btn_pattern, btn_replacement, content)

    # 2. Replace the modal HTML
    modal_pattern = r"<!-- SCORE MODAL -->\n<div class=\"modal-overlay\" id=\"scoreModal\">\n  <div class=\"modal-box\">\n    <div class=\"modal-title\">✏️ Actualizează scorul</div>\n    <form method=\"POST\" id=\"scoreForm\">\n      <div class=\"modal-vs\">\n        <div class=\"modal-team-block\">\n          <div class=\"modal-team-name\" id=\"mTeam1\"></div>\n          <input class=\"modal-score-input\" type=\"number\" name=\"score1\" id=\"mScore1\" value=\"0\" min=\"0\"/>\n        </div>\n        <div class=\"modal-vs-sep\">VS</div>\n        <div class=\"modal-team-block\">\n          <div class=\"modal-team-name\" id=\"mTeam2\"></div>\n          <input class=\"modal-score-input\" type=\"number\" name=\"score2\" id=\"mScore2\" value=\"0\" min=\"0\"/>\n        </div>\n      </div>\n      <div class=\"form-group\" style=\"margin-bottom:20px\">\n        <label class=\"form-label\">Câștigător</label>\n        <select name=\"winner_id\" id=\"mWinner\" class=\"form-control\" required></select>\n      </div>\n      <div style=\"display:flex;gap:10px\">\n        <button type=\"submit\" class=\"btn btn-primary\" style=\"flex:1\">Salvează</button>\n        <button type=\"button\" onclick=\"closeModal\(\)\" class=\"btn btn-ghost\">Anulează</button>\n      </div>\n    </form>\n  </div>\n</div>"

    modal_replacement = """<!-- SCORE MODAL -->
<div class="modal-overlay" id="scoreModal">
  <div class="modal-box" style="max-width:450px;">
    <div class="modal-title" id="mTitle">✏️ Actualizează scorul</div>
    <form method="POST" id="scoreForm">
      <div id="mGamesContainer" style="max-height:300px;overflow-y:auto;margin-bottom:20px;padding-right:10px;">
        <!-- Dynamically generated rows go here -->
      </div>
      
      <div class="form-group" style="margin-bottom:20px" id="winnerSelectGroup">
        <label class="form-label">Câștigător (Dacă seria este încheiată)</label>
        <select name="winner_id" id="mWinner" class="form-control"></select>
      </div>
      <div style="display:flex;gap:10px">
        <button type="submit" class="btn btn-primary" style="flex:1">Salvează Scorul</button>
        <button type="button" onclick="closeModal()" class="btn btn-ghost">Anulează</button>
      </div>
    </form>
  </div>
</div>"""

    content = content.replace(
        "<!-- SCORE MODAL -->\n<div class=\"modal-overlay\" id=\"scoreModal\">\n  <div class=\"modal-box\">\n    <div class=\"modal-title\">✏️ Actualizează scorul</div>\n    <form method=\"POST\" id=\"scoreForm\">\n      <div class=\"modal-vs\">\n        <div class=\"modal-team-block\">\n          <div class=\"modal-team-name\" id=\"mTeam1\"></div>\n          <input class=\"modal-score-input\" type=\"number\" name=\"score1\" id=\"mScore1\" value=\"0\" min=\"0\"/>\n        </div>\n        <div class=\"modal-vs-sep\">VS</div>\n        <div class=\"modal-team-block\">\n          <div class=\"modal-team-name\" id=\"mTeam2\"></div>\n          <input class=\"modal-score-input\" type=\"number\" name=\"score2\" id=\"mScore2\" value=\"0\" min=\"0\"/>\n        </div>\n      </div>\n      <div class=\"form-group\" style=\"margin-bottom:20px\">\n        <label class=\"form-label\">Câștigător</label>\n        <select name=\"winner_id\" id=\"mWinner\" class=\"form-control\" required></select>\n      </div>\n      <div style=\"display:flex;gap:10px\">\n        <button type=\"submit\" class=\"btn btn-primary\" style=\"flex:1\">Salvează</button>\n        <button type=\"button\" onclick=\"closeModal()\" class=\"btn btn-ghost\">Anulează</button>\n      </div>\n    </form>\n  </div>\n</div>",
        modal_replacement
    )

    # 3. Replace the JS function
    js_pattern = r"function openModal\(mid, t1, t2, t1id, t2id\) \{\n  document\.getElementById\('mTeam1'\)\.textContent = t1;\n  document\.getElementById\('mTeam2'\)\.textContent = t2;\n  document\.getElementById\('scoreForm'\)\.action = '/turnee/meci/' \+ mid \+ '/scor';\n  const sel = document\.getElementById\('mWinner'\);\n  sel\.innerHTML = `<option value=\"\$\{t1id\}\">\$\{t1\}</option><option value=\"\$\{t2id\}\">\$\{t2\}</option>`;\n  document\.getElementById\('scoreModal'\)\.classList\.add\('open'\);\n\}"

    js_replacement = """function openModal(mid, t1, t2, t1id, t2id, bestOf, gamesDataStr) {
  document.getElementById('mTitle').textContent = `✏️ Actualizează scorul (BO${bestOf})`;
  document.getElementById('scoreForm').action = '/turnee/meci/' + mid + '/scor';
  
  const sel = document.getElementById('mWinner');
  sel.innerHTML = `<option value="">-- Se alege automat --</option><option value="${t1id}">${t1}</option><option value="${t2id}">${t2}</option>`;
  if(bestOf > 1) {
    document.getElementById('winnerSelectGroup').style.display = 'none';
  } else {
    document.getElementById('winnerSelectGroup').style.display = 'block';
  }
  
  const container = document.getElementById('mGamesContainer');
  container.innerHTML = '';
  
  let games = [];
  try {
    games = JSON.parse(gamesDataStr || '[]');
  } catch(e) {}

  for(let i=1; i<=bestOf; i++) {
    let s1 = '', s2 = '';
    const prev = games.find(g => g.game === i);
    if(prev) {
      s1 = prev.score1;
      s2 = prev.score2;
    }
    
    const row = document.createElement('div');
    row.style.marginBottom = '15px';
    row.style.padding = '10px';
    row.style.background = 'var(--bg3)';
    row.style.borderRadius = '6px';
    row.style.border = '1px solid var(--border)';
    
    row.innerHTML = `
      <div style="font-size:12px;color:var(--cyan);font-weight:700;margin-bottom:8px;">JOCUL ${i}</div>
      <div class="modal-vs" style="margin-bottom:0;">
        <div class="modal-team-block">
          <div class="modal-team-name" style="font-size:12px">${t1}</div>
          <input class="modal-score-input" style="font-size:20px;padding:6px;" type="number" name="game${i}_score1" value="${s1}" min="0"/>
        </div>
        <div class="modal-vs-sep" style="padding-top:20px;font-size:14px">VS</div>
        <div class="modal-team-block">
          <div class="modal-team-name" style="font-size:12px">${t2}</div>
          <input class="modal-score-input" style="font-size:20px;padding:6px;" type="number" name="game${i}_score2" value="${s2}" min="0"/>
        </div>
      </div>
    `;
    container.appendChild(row);
  }
  
  // if BO1, change name to just score1, score2
  if(bestOf == 1) {
      container.innerHTML = `
      <div class="modal-vs" style="margin-bottom:0;">
        <div class="modal-team-block">
          <div class="modal-team-name" style="font-size:14px">${t1}</div>
          <input class="modal-score-input" type="number" name="score1" value="${games[0]?games[0].score1:0}" min="0"/>
        </div>
        <div class="modal-vs-sep" style="padding-top:20px;font-size:18px">VS</div>
        <div class="modal-team-block">
          <div class="modal-team-name" style="font-size:14px">${t2}</div>
          <input class="modal-score-input" type="number" name="score2" value="${games[0]?games[0].score2:0}" min="0"/>
        </div>
      </div>
      `;
  }

  document.getElementById('scoreModal').classList.add('open');
}"""
    
    content = re.sub(js_pattern, js_replacement, content)

    with open('app/templates/tournaments/bracket.html', 'w', encoding='utf-8') as f:
        f.write(content)
        
    print("Patched bracket.html successfully.")

if __name__ == '__main__':
    patch()
