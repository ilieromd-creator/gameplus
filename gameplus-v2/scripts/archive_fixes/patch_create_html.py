import os

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates\tournaments\create.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

pubg_include = """
      <div id="pubg-options" style="display: none;">
        {% include 'tournaments/forms/pubg.html' %}
      </div>
"""

js_code = """
{% block extra_js %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    const gameSelect = document.getElementById('game');
    const pubgOptions = document.getElementById('pubg-options');
    const formatSelect = document.getElementById('format');
    
    function updateForms() {
        const game = gameSelect.value;
        if (game === 'pubg' || game === 'pubg_mobile') {
            pubgOptions.style.display = 'block';
            formatSelect.closest('.form-group').style.display = 'none'; // Hide generic format
        } else {
            pubgOptions.style.display = 'none';
            formatSelect.closest('.form-group').style.display = 'block';
        }
    }
    
    gameSelect.addEventListener('change', updateForms);
    updateForms();
});
</script>
{% endblock %}
"""

if 'id="pubg-options"' not in content:
    # Insert pubg_include before <div class="form-group"> ... max_teams
    content = content.replace(
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px; margin-bottom: 1rem;">\n        <div class="form-group">\n          <label class="form-label" for="format">Tip Bracket *</label>',
        pubg_include + '\n      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px; margin-bottom: 1rem;">\n        <div class="form-group">\n          <label class="form-label" for="format">Tip Bracket *</label>'
    )
    
if 'pubg-options' in content and 'gameSelect.addEventListener' not in content:
    content += js_code
    
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("create.html patched!")
