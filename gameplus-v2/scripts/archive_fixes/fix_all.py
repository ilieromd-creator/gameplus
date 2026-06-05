import os

for path in ['app/auth/routes.py', 'app/main/routes.py', 'app/main/utils.py', 'app/tournaments/routes.py']:
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if 'from datetime import timezone' not in content:
        content = content.replace('from datetime import datetime', 'from datetime import datetime, timezone')
    content = content.replace('datetime.utcnow()', 'datetime.now(timezone.utc)')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

if os.path.exists('chat/server.js'):
    os.rename('chat/server.js', 'chat/server.js.disabled')
if os.path.exists('chat/package.json'):
    os.rename('chat/package.json', 'chat/package.json.disabled')
