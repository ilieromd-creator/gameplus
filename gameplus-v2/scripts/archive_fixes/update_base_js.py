with open('app/templates/base.html', 'r', encoding='utf-8') as f:
    content = f.read()

old_fetch = """  function checkNotifications() {
    Promise.all([
      fetch('/api/notificari/necitite').then(r => r.json()),
      fetch('/api/challenges/pending').then(r => r.json())
    ]).then(([notifs, challenges]) => {"""

new_fetch = """  function checkNotifications() {
    Promise.all([
      fetch('/api/notificari/necitite').then(r => r.json()),
      fetch('/api/challenges/pending').then(r => r.json()),
      fetch('/api/friend_requests/pending').then(r => r.json()),
      fetch('/api/team_invites/pending').then(r => r.json())
    ]).then(([notifs, challenges, friendReqs, teamInvites]) => {"""

content = content.replace(old_fetch, new_fetch)


old_html_logic = """        const totalCount = notifs.length + challenges.length;
        
        if (badge && totalCount > 0) {"""

new_html_logic = """        const totalCount = notifs.length + challenges.length + friendReqs.length + teamInvites.length;
        
        if (badge && totalCount > 0) {"""

content = content.replace(old_html_logic, new_html_logic)

# Now inject the HTML for friend requests and team invites
old_challenges_loop = """            // Render Challenges first
            challenges.forEach(c => {"""

new_render_blocks = """            // Render Friend Requests
            friendReqs.forEach(fr => {
              html += `
                <div style="padding: 12px; border-bottom: 1px solid var(--border); font-size: 12px; background: rgba(0,229,255,0.05); transition: background 0.2s;">
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong style="color: var(--cyan);"><i class="fa-solid fa-user-plus"></i> Cerere Prietenie!</strong>
                    <span style="color: #666; font-size: 10px;">${fr.created_at}</span>
                  </div>
                  <p style="color: #bbb; margin-top: 4px; font-size: 11px;"><strong>${fr.sender}</strong> vrea să fie prieten cu tine.</p>
                  <div style="display: flex; gap: 5px; margin-top: 10px;">
                    <form method="POST" action="/prietenie/${fr.id}/accept" style="margin:0; flex:1;">
                      <input type="hidden" name="csrf_token" value="${CSRF_TOKEN}">
                      <button type="submit" style="width: 100%; background: #00ff66; color: #000; font-size: 10px; font-weight: 800; padding: 6px; text-transform: uppercase; border: none; cursor: pointer;">Acceptă</button>
                    </form>
                    <form method="POST" action="/prietenie/${fr.id}/reject" style="margin:0; flex:1;">
                      <input type="hidden" name="csrf_token" value="${CSRF_TOKEN}">
                      <button type="submit" style="width: 100%; background: #1f1f2e; color: #fff; font-size: 10px; font-weight: 800; padding: 6px; text-transform: uppercase; border: none; cursor: pointer;">Refuză</button>
                    </form>
                  </div>
                </div>
              `;
            });

            // Render Team Invites
            teamInvites.forEach(ti => {
              html += `
                <div style="padding: 12px; border-bottom: 1px solid var(--border); font-size: 12px; background: rgba(255,165,0,0.05); transition: background 0.2s;">
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong style="color: orange;"><i class="fa-solid fa-users"></i> Invitație Echipă!</strong>
                    <span style="color: #666; font-size: 10px;">${ti.created_at}</span>
                  </div>
                  <p style="color: #bbb; margin-top: 4px; font-size: 11px;">Ești invitat în echipa <strong>${ti.team_name}</strong>.</p>
                  <div style="display: flex; gap: 5px; margin-top: 10px;">
                    <form method="POST" action="/echipa/invitatie/${ti.id}/accept" style="margin:0; flex:1;">
                      <input type="hidden" name="csrf_token" value="${CSRF_TOKEN}">
                      <button type="submit" style="width: 100%; background: #00ff66; color: #000; font-size: 10px; font-weight: 800; padding: 6px; text-transform: uppercase; border: none; cursor: pointer;">Acceptă</button>
                    </form>
                    <form method="POST" action="/echipa/invitatie/${ti.id}/reject" style="margin:0; flex:1;">
                      <input type="hidden" name="csrf_token" value="${CSRF_TOKEN}">
                      <button type="submit" style="width: 100%; background: #1f1f2e; color: #fff; font-size: 10px; font-weight: 800; padding: 6px; text-transform: uppercase; border: none; cursor: pointer;">Refuză</button>
                    </form>
                  </div>
                </div>
              `;
            });

            // Render Challenges first
            challenges.forEach(c => {"""

content = content.replace(old_challenges_loop, new_render_blocks)

with open('app/templates/base.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated base.html")
