import shutil

src = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\forms\pubg.html'
dst = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\forms\pubg_mobile.html'

shutil.copy(src, dst)
print("Copied premium design to pubg_mobile.html")

# Now let's create the generic premium design
generic = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\forms\generic.html'

with open(src, 'r', encoding='utf-8') as f:
    pubg_content = f.read()
    
# Replace the format block
pubg_format_block = """      <div class="premium-grid mb-4">
        <div class="form-group">
          <label class="premium-label" for="type">Tip Turneu *</label>
          <select id="type" name="type" class="premium-input form-control" required>
            <option value="team">Echipe (ex. 5v5)</option>
            <option value="solo">Individual (1v1 / Solo)</option>
            <option value="2v2">2 vs 2</option>
            <option value="3v3">3 vs 3</option>
            <option value="4v4">4 vs 4</option>
          </select>
        </div>
        
        <div class="form-group">
          <label class="premium-label" for="format">Tip Bracket (Sistem) *</label>
          <select id="format" name="format" class="premium-input form-control" required>
            <option value="battle_royale">Battle Royale (SUPER Points)</option>
            <option value="single_elimination">Eliminare Directă (Fără grupe)</option>
            <option value="groups_knockout">Grupe + Eliminare Directă</option>
          </select>
        </div>
      </div>
      
      <div class="premium-grid mb-4">
        <div class="form-group">
          <label class="premium-label" for="max_teams">Nr. Maxim Participanți *</label>
          <select id="max_teams" name="max_teams" class="premium-input form-control">
            <option value="16">16 (1 Lobby)</option>
            <option value="24" selected>24</option>
            <option value="32">32</option>
            <option value="64">64</option>
          </select>
        </div>
        <div class="form-group">
          <label class="premium-label" for="perspective">Perspectivă *</label>
          <select id="perspective" name="perspective" class="premium-input form-control" required>
            <option value="FPP">FPP (First-Person)</option>
            <option value="TPP">TPP (Third-Person)</option>
          </select>
        </div>
      </div>
      
      <div class="premium-grid mb-4">
        <div class="form-group">
          <label class="premium-label" for="platform">Platformă *</label>
          <select id="platform" name="platform" class="premium-input form-control" required>
            <option value="PC">PC</option>
            <option value="Xbox">Xbox</option>
            <option value="mobile">Mobile</option>
            <option value="PS">PlayStation</option>
          </select>
        </div>
        <div class="form-group">
          <label class="premium-label" for="region">Regiune *</label>
          <select id="region" name="region" class="premium-input form-control" required>
            <option value="Moldova">Moldova</option>
            <option value="Europa">Europa</option>
            <option value="Global">Global</option>
          </select>
        </div>
      </div>
      
      <div class="form-group mb-4">
        <label class="premium-label">Hărți Selectate (Map Pool)</label>
        <div class="map-pool-container">
            <label class="map-pill"><input type="checkbox" name="map_pool" value="Erangel" checked><span class="pill-text">Erangel</span></label>
            <label class="map-pill"><input type="checkbox" name="map_pool" value="Miramar" checked><span class="pill-text">Miramar</span></label>
            <label class="map-pill"><input type="checkbox" name="map_pool" value="Sanhok"><span class="pill-text">Sanhok</span></label>
            <label class="map-pill"><input type="checkbox" name="map_pool" value="Taego"><span class="pill-text">Taego</span></label>
            <label class="map-pill"><input type="checkbox" name="map_pool" value="Rondo"><span class="pill-text">Rondo</span></label>
        </div>
      </div>"""

generic_format_block = """      <div class="premium-grid mb-4">
        <div class="form-group">
          <label class="premium-label" for="type">Tip Turneu *</label>
          <select id="type" name="type" class="premium-input form-control" required>
            <option value="team">Echipe (ex. 5v5)</option>
            <option value="solo">Individual (1v1 / Solo)</option>
            <option value="2v2">2 vs 2</option>
            <option value="3v3">3 vs 3</option>
            <option value="4v4">4 vs 4</option>
          </select>
        </div>
        
        <div class="form-group">
          <label class="premium-label" for="format">Tip Bracket (Sistem) *</label>
          <select id="format" name="format" class="premium-input form-control" required>
            <option value="single_elimination">Eliminare Directă (Fără grupe)</option>
            <option value="groups_knockout">Grupe + Eliminare Directă</option>
            <option value="double_elimination">Double Elimination</option>
            <option value="swiss">Sistem Elvețian (Swiss)</option>
            <option value="round_robin">Toți contra toți (Round Robin)</option>
          </select>
        </div>
      </div>
      
      <div class="premium-grid mb-4">
        <div class="form-group">
          <label class="premium-label" for="max_teams">Nr. Maxim Participanți *</label>
          <select id="max_teams" name="max_teams" class="premium-input form-control">
            <option value="4">4</option>
            <option value="8" selected>8</option>
            <option value="16">16</option>
            <option value="32">32</option>
            <option value="64">64</option>
            <option value="128">128</option>
            <option value="256">256</option>
          </select>
        </div>
        <div class="form-group">
          <label class="premium-label" for="best_of">Format Meci (Serii) *</label>
          <select id="best_of" name="best_of" class="premium-input form-control" required>
            <option value="1">BO1 (1 meci)</option>
            <option value="3">BO3 (Cel mai bun din 3)</option>
            <option value="5">BO5 (Cel mai bun din 5)</option>
            <option value="7">BO7 (Cel mai bun din 7)</option>
          </select>
        </div>
      </div>
      
      <div class="premium-grid mb-4">
        <div class="form-group">
          <label class="premium-label" for="platform">Platformă *</label>
          <select id="platform" name="platform" class="premium-input form-control" required>
            <option value="PC">PC</option>
            <option value="Xbox">Xbox</option>
            <option value="mobile">Mobile</option>
            <option value="PS">PlayStation</option>
          </select>
        </div>
        <div class="form-group">
          <label class="premium-label" for="region">Regiune *</label>
          <select id="region" name="region" class="premium-input form-control" required>
            <option value="Moldova">Moldova</option>
            <option value="Europa">Europa</option>
            <option value="Global">Global</option>
          </select>
        </div>
      </div>
      
      <div class="form-group mb-4">
        <label class="premium-label" for="map_pool">Map Pool (Hărți)</label>
        <input id="map_pool" name="map_pool" type="text" class="premium-input form-control" placeholder="ex: Mirage, Inferno, Nuke"/>
      </div>"""

generic_content = pubg_content.replace(pubg_format_block, generic_format_block)

with open(generic, 'w', encoding='utf-8') as f:
    f.write(generic_content)

print("Created generic.html premium design!")
