with open('app/templates/profile.html', 'r', encoding='utf-8') as f:
    content = f.read()

import re

# Look for the end of the profile-actions block for non-owners
new_block = """                  <form method="POST" action="{{ url_for('main.add_friend', user_id=profile_user.id) }}" style="margin: 0;">
                    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                    <button type="submit" class="btn-action btn-action-primary">
                       <i class="fa-solid fa-user-plus"></i>Adaugă Prieten</button>
                  </form>
                {% endif %}
                
                {% if current_user_owned_teams %}
                  {% if current_user_owned_teams|length == 1 %}
                    <form method="POST" action="{{ url_for('teams.invite_member', id=current_user_owned_teams[0].id) }}" style="margin: 0;">
                      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                      <input type="hidden" name="username" value="{{ profile_user.username }}">
                      <button type="submit" class="btn-action" style="background: rgba(255, 165, 0, 0.1); border: 1px solid rgba(255, 165, 0, 0.3); color: orange;">
                        <i class="fa-solid fa-users"></i> Invită în Echipă
                      </button>
                    </form>
                  {% else %}
                    <button class="btn-action" style="background: rgba(255, 165, 0, 0.1); border: 1px solid rgba(255, 165, 0, 0.3); color: orange;" onclick="document.getElementById('inviteModal').style.display='flex'">
                      <i class="fa-solid fa-users"></i> Invită în Echipă
                    </button>
                  {% endif %}
                {% endif %}"""

content = re.sub(r'                  <form method="POST" action="\{\{ url_for\(\'main.add_friend\', user_id=profile_user\.id\) \}\}" style="margin: 0;">.*?\{% endif %\}', new_block, content, flags=re.DOTALL)

# Add Modal
modal_html = """
<!-- Invite Modal -->
<div id="inviteModal" style="display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); z-index: 9999; align-items: center; justify-content: center; backdrop-filter: blur(5px);">
  <div style="background: var(--bg); border: 1px solid var(--border); border-radius: 16px; padding: 30px; width: 90%; max-width: 400px; position: relative;">
    <button onclick="document.getElementById('inviteModal').style.display='none'" style="position: absolute; top: 15px; right: 15px; background: none; border: none; color: var(--text3); font-size: 20px; cursor: pointer;">
      <i class="fa-solid fa-times"></i>
    </button>
    <h3 style="color: white; margin-top: 0; font-size: 20px; margin-bottom: 20px; text-align: center;">Alege Echipa</h3>
    
    <div style="display: flex; flex-direction: column; gap: 10px;">
      {% for team in current_user_owned_teams %}
        <form method="POST" action="{{ url_for('teams.invite_member', id=team.id) }}" style="margin: 0;">
          <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
          <input type="hidden" name="username" value="{{ profile_user.username }}">
          <button type="submit" style="width: 100%; background: rgba(255,165,0,0.1); border: 1px solid rgba(255,165,0,0.3); color: orange; padding: 12px; border-radius: 12px; font-weight: 800; cursor: pointer; text-transform: uppercase; font-size: 14px; transition: 0.2s;">
            {{ team.name }}
          </button>
        </form>
      {% endfor %}
    </div>
  </div>
</div>
"""

if 'id="inviteModal"' not in content:
    content = content.replace('{% endblock %}', modal_html + '\n{% endblock %}')

with open('app/templates/profile.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Profile template updated')
