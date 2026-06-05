import re

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # User 1 & 2
    content = re.sub(
        r'\{\{\s*url_for\(\'static\',\s*filename=\'profile_pics/\'\s*\+\s*\((match\.user([12])\.avatar_file)\s*if\s*\2\s*!=\s*\'default_user\.png\'\s*else\s*\'default_user\.png\'\)\)\s*\}\}',
        r"{{ url_for('static', filename='profile_pics/' + \1) if \1 and \1 != 'default_user.png' else 'https://ui-avatars.com/api/?name=' + match.user\2.username|urlencode + '&background=random&color=fff&bold=true' }}",
        content
    )
    
    # Team 1 & 2
    content = re.sub(
        r'\{\{\s*url_for\(\'static\',\s*filename=\'team_pics/\'\s*\+\s*\((match\.team([12])\.logo_file)\s*if\s*\2\s*!=\s*\'default_team\.png\'\s*else\s*\'default_team\.png\'\)\)\s*\}\}',
        r"{{ url_for('static', filename='team_pics/' + \1) if \1 and \1 != 'default_team.png' else 'https://ui-avatars.com/api/?name=' + match.team\2.name|urlencode + '&background=random&color=fff&bold=true' }}",
        content
    )

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

fix_file(r'C:\Users\tinek\Desktop\gameplus-v2\app\templates\tournaments\detail.html')
print("Fixed detail.html")
