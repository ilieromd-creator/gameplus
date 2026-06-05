with open('app/templates/teams/detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_heading = """        <div>
          <h2 style="font-size: 20px; font-weight: 900; margin-bottom: 20px; color: white; display: flex; align-items: center; gap: 10px; text-transform: uppercase;">
            <i class="fa-solid fa-users" style="color: var(--cyan);"></i> Roster Activ
          </h2>"""

new_heading = """        <div>
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 15px;">
            <h2 style="font-size: 20px; font-weight: 900; margin: 0; color: white; display: flex; align-items: center; gap: 10px; text-transform: uppercase;">
              <i class="fa-solid fa-users" style="color: var(--cyan);"></i> Roster Activ
            </h2>
            
            {% if current_user.is_authenticated and current_user.id == team.owner_id %}
            <form method="POST" action="{{ url_for('teams.invite_member', id=team.id) }}" style="display: flex; gap: 10px; align-items: center; margin: 0; background: rgba(255,255,255,0.02); padding: 5px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);">
              <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
              <input type="text" name="username" placeholder="Nume utilizator..." required style="background: rgba(0,0,0,0.5); border: 1px solid rgba(255,255,255,0.1); color: white; padding: 10px 15px; border-radius: 8px; font-size: 13px; outline: none; min-width: 150px;">
              <button type="submit" style="background: linear-gradient(135deg, rgba(255, 165, 0, 0.2), rgba(255, 165, 0, 0.05)); border: 1px solid rgba(255, 165, 0, 0.4); color: orange; padding: 10px 20px; border-radius: 8px; font-size: 13px; font-weight: 800; cursor: pointer; text-transform: uppercase; transition: 0.2s;" onmouseover="this.style.background='rgba(255,165,0,0.3)'" onmouseout="this.style.background='linear-gradient(135deg, rgba(255, 165, 0, 0.2), rgba(255, 165, 0, 0.05))'">
                <i class="fa-solid fa-user-plus"></i> Invită
              </button>
            </form>
            {% endif %}
          </div>"""

content = content.replace(old_heading, new_heading)

with open('app/templates/teams/detail.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Team detail updated')
