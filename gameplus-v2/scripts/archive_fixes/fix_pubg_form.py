import os

generic_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\forms\generic.html'
pubg_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\forms\pubg.html'
pubg_mobile_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\forms\pubg_mobile.html'

with open(generic_path, 'r', encoding='utf-8') as f:
    content = f.read()

pubg_specific_fields = """
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px; margin-bottom: 1rem;">
        <div class="form-group">
          <label class="form-label" for="format">Tip Bracket (Sistem) *</label>
          <select id="format" name="format" class="form-control" required>
            <option value="battle_royale">Battle Royale (SUPER Points)</option>
            <option value="single_elimination">Eliminare Directă (Fără grupe)</option>
            <option value="groups_knockout">Grupe + Eliminare Directă</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label" for="perspective">Perspectivă *</label>
          <select id="perspective" name="perspective" class="form-control" required>
            <option value="FPP">FPP (First-Person)</option>
            <option value="TPP">TPP (Third-Person)</option>
          </select>
        </div>
      </div>
      
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px; margin-bottom: 1rem;">
        <div class="form-group">
          <label class="form-label" for="max_teams">Nr. maxim participanți (Echipe) *</label>
          <select id="max_teams" name="max_teams" class="form-control">
            <option value="16">16 (1 Lobby)</option>
            <option value="24" selected>24</option>
            <option value="32">32</option>
            <option value="64">64</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">Hărți Selectate (Map Pool)</label>
          <div style="display: flex; gap: 15px; flex-wrap: wrap; margin-top: 8px;">
            <label style="color: white; display: flex; align-items: center; gap: 5px;"><input type="checkbox" name="map_pool" value="Erangel" checked> Erangel</label>
            <label style="color: white; display: flex; align-items: center; gap: 5px;"><input type="checkbox" name="map_pool" value="Miramar" checked> Miramar</label>
            <label style="color: white; display: flex; align-items: center; gap: 5px;"><input type="checkbox" name="map_pool" value="Sanhok"> Sanhok</label>
            <label style="color: white; display: flex; align-items: center; gap: 5px;"><input type="checkbox" name="map_pool" value="Taego"> Taego</label>
            <label style="color: white; display: flex; align-items: center; gap: 5px;"><input type="checkbox" name="map_pool" value="Rondo"> Rondo</label>
          </div>
        </div>
      </div>
"""

# Find where to replace in generic.html
# We'll replace the two grids: format/max_teams and platform/region ... wait, platform and region are needed.
# Let's replace the grid containing format and max_teams, AND the grid containing best_of and map_pool.

# Let's just do targeted string replacements on the generic content.
content = content.replace(
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px; margin-bottom: 1rem;">\n        <div class="form-group">\n          <label class="form-label" for="format">Tip Bracket *</label>',
    pubg_specific_fields + '\n      <!-- REPLACED -->'
)

# Remove the original format and max_teams grid
# Wait, my replace above will leave the old max_teams dropdown hanging. 
# It's better to just manually construct the replacement string.

# I will use a regex or split
import re

# Remove the block from `<div class="form-group">\n          <label class="form-label" for="format">Tip Bracket *</label>` up to the end of that grid.
pattern1 = re.compile(r'<div class="form-group">\s*<label class="form-label" for="format">Tip Bracket \*</label>.*?</div>\s*</div>', re.DOTALL)
content = pattern1.sub(pubg_specific_fields, content, count=1)

# Remove best_of block
pattern2 = re.compile(r'<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px; margin-bottom: 1rem;">\s*<div class="form-group">\s*<label class="form-label" for="best_of">Format Meci \(Serii\) \*</label>.*?</div>\s*</div>', re.DOTALL)
content = pattern2.sub('', content)

# Remove map_pool from where it was originally
pattern3 = re.compile(r'<div class="form-group">\s*<label class="form-label" for="map_pool">Map Pool \(Hărți\)</label>.*?</div>', re.DOTALL)
content = pattern3.sub('', content)


with open(pubg_path, 'w', encoding='utf-8') as f:
    f.write(content)

with open(pubg_mobile_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("pubg.html and pubg_mobile.html created successfully!")
