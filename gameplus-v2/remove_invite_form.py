import re

with open('app/templates/teams/detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = r'<!-- Invite Form -->\s*<hr[^>]*>\s*<form method="POST" action="\{\{\s*url_for\(\'teams.invite_member\',\s*id=team.id\)\s*\}\}"[^>]*>.*?<\/form>'

content = re.sub(pattern, '', content, flags=re.DOTALL)

with open('app/templates/teams/detail.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Removed old invite form")
