import re

with open('app/templates/teams/detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

# I will find the div wrapper that holds both the H2 and the form
pattern = r'          <div style="display: flex; justify-content: flex-start; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 15px;">\s*<h2[^>]*>\s*<i[^>]*></i> Roster Activ\s*</h2>\s*\{% if current_user\.is_authenticated and current_user\.id == team\.owner_id %\}\s*<form method="POST" action="\{\{ url_for\(\'teams\.invite_member\', id=team\.id\) \}\}" style="display: flex; gap: 10px; align-items: center; margin: 0; background: rgba\(255,255,255,0\.02\); padding: 5px; border-radius: 12px; border: 1px solid rgba\(255,255,255,0\.05\);">\s*<input type="hidden" name="csrf_token" value="\{\{ csrf_token\(\) \}\}">\s*<input type="text" name="username" placeholder="Nume utilizator\.\.\." required style="background: rgba\(0,0,0,0\.5\); border: 1px solid rgba\(255,255,255,0\.1\); color: white; padding: 10px 15px; border-radius: 8px; font-size: 13px; outline: none; min-width: 150px;">\s*<button type="submit" style="background: linear-gradient\(135deg, rgba\(255, 165, 0, 0\.2\), rgba\(255, 165, 0, 0\.05\)\); border: 1px solid rgba\(255, 165, 0, 0\.4\); color: orange; padding: 10px 20px; border-radius: 8px; font-size: 13px; font-weight: 800; cursor: pointer; text-transform: uppercase; transition: 0\.2s;" onmouseover="this\.style\.background=\'rgba\(255,165,0,0\.3\)\'" onmouseout="this\.style\.background=\'linear-gradient\(135deg, rgba\(255, 165, 0, 0\.2\), rgba\(255, 165, 0, 0\.05\)\)\'">\s*<i class="fa-solid fa-user-plus"></i> Invită\s*</button>\s*</form>\s*\{% endif %\}\s*</div>'

new_block = """          <div style="display: flex; flex-direction: column; align-items: flex-start; margin-bottom: 20px; gap: 15px;">
            {% if current_user.is_authenticated and current_user.id == team.owner_id %}
            <form method="POST" action="{{ url_for('teams.invite_member', id=team.id) }}" style="display: flex; gap: 10px; align-items: center; margin: 0; background: rgba(255,255,255,0.02); padding: 5px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);">
              <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
              <input type="text" name="username" placeholder="Nume utilizator..." required style="background: rgba(0,0,0,0.5); border: 1px solid rgba(255,255,255,0.1); color: white; padding: 10px 15px; border-radius: 8px; font-size: 13px; outline: none; min-width: 150px;">
              <button type="submit" style="background: linear-gradient(135deg, rgba(255, 165, 0, 0.2), rgba(255, 165, 0, 0.05)); border: 1px solid rgba(255, 165, 0, 0.4); color: orange; padding: 10px 20px; border-radius: 8px; font-size: 13px; font-weight: 800; cursor: pointer; text-transform: uppercase; transition: 0.2s;" onmouseover="this.style.background='rgba(255,165,0,0.3)'" onmouseout="this.style.background='linear-gradient(135deg, rgba(255, 165, 0, 0.2), rgba(255, 165, 0, 0.05))'">
                <i class="fa-solid fa-user-plus"></i> Invită
              </button>
            </form>
            {% endif %}
            
            <h2 style="font-size: 20px; font-weight: 900; margin: 0; color: white; display: flex; align-items: center; gap: 10px; text-transform: uppercase;">
              <i class="fa-solid fa-users" style="color: var(--cyan);"></i> Roster Activ
            </h2>
          </div>"""

# Replace
if not re.search(pattern, content):
    print("Pattern not found! Trying without strict regex...")
    # Just do a substring replacement on the known text order
    content = content.replace('<i class="fa-solid fa-users" style="color: var(--cyan);"></i> Roster Activ\n            </h2>\n            \n            {% if current_user.is_authenticated and current_user.id == team.owner_id %}', '{% if current_user.is_authenticated and current_user.id == team.owner_id %}')
    
    # Wait, simple split might be safer
    parts = content.split('<h2 style="font-size: 20px; font-weight: 900; margin: 0; color: white; display: flex; align-items: center; gap: 10px; text-transform: uppercase;">\n              <i class="fa-solid fa-users" style="color: var(--cyan);"></i> Roster Activ\n            </h2>')
    
    if len(parts) == 2:
        # parts[0] has the start of the div
        # parts[1] has the form, followed by {% endif %}, followed by </div>
        form_part = parts[1].split('{% endif %}')[0] + '{% endif %}'
        rest = parts[1].split('{% endif %}')[1]
        
        # reconstruct
        new_content = parts[0] + form_part + '\n            <h2 style="font-size: 20px; font-weight: 900; margin: 0; color: white; display: flex; align-items: center; gap: 10px; text-transform: uppercase;">\n              <i class="fa-solid fa-users" style="color: var(--cyan);"></i> Roster Activ\n            </h2>' + rest
        
        # also change flex direction
        new_content = new_content.replace('display: flex; justify-content: flex-start; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 15px;', 'display: flex; flex-direction: column; align-items: flex-start; margin-bottom: 20px; gap: 15px;')
        content = new_content
        print("Replaced with split")
else:
    content = re.sub(pattern, new_block, content)
    print("Replaced with regex")

with open('app/templates/teams/detail.html', 'w', encoding='utf-8') as f:
    f.write(content)

