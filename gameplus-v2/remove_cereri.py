import re

with open('app/templates/teams/detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = r'<!-- Cereri \(Doar Lider\) -->\s*\{% if current_user\.is_authenticated and current_user\.id == team\.owner_id %\}.*?\{% else %\}\s*<p style="color: var\(--text3\); font-size: 12px; margin: 0; text-align: center;">Nicio cerere nouă\.</p>\s*\{% endif %\}\s*</div>\s*</div>\s*\{% endif %\}'

# The regex above might be too strict. Let's just find the start and carefully find the end
start_marker = "<!-- Cereri (Doar Lider) -->"
# We know the block ends right before "<!-- Team Chat (Doar Membri) -->"
end_marker = "<!-- Team Chat (Doar Membri) -->"

if start_marker in content and end_marker in content:
    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)
    content = content[:start_idx] + content[end_idx:]
    
    with open('app/templates/teams/detail.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Removed Cereri section successfully using substring match.")
else:
    print("Could not find markers.")
