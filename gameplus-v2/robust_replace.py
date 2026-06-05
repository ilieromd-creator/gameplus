import os
import re

template_dir = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates'

emoji_map = {
    '🏢': '<i class="fa-solid fa-building"></i>',
    '🏆': '<i class="fa-solid fa-trophy"></i>',
    '⚔️': '<i class="fa-solid fa-crosshairs"></i>',
    '🎮': '<i class="fa-solid fa-gamepad"></i>',
    '📊': '<i class="fa-solid fa-chart-simple"></i>',
    '🎲': '<i class="fa-solid fa-dice"></i>',
    '⚙️': '<i class="fa-solid fa-gear"></i>',
    '🎯': '<i class="fa-solid fa-bullseye"></i>',
    '⚡': '<i class="fa-solid fa-bolt"></i>',
    '🛡️': '<i class="fa-solid fa-shield-halved"></i>',
    '⚽': '<i class="fa-solid fa-futbol"></i>',
    '🔫': '<i class="fa-solid fa-gun"></i>',
    '🏃': '<i class="fa-solid fa-person-running"></i>',
    '🏰': '<i class="fa-brands fa-fort-awesome"></i>',
    '📱': '<i class="fa-solid fa-mobile-screen"></i>',
    '👑': '<i class="fa-solid fa-crown"></i>',
    '🏎️': '<i class="fa-solid fa-car"></i>',
    '⭐': '<i class="fa-solid fa-star"></i>',
    '🔥': '<i class="fa-solid fa-fire" style="color: #ffaa00;"></i>',
    '🔒': '<i class="fa-solid fa-lock"></i>',
    '✅': '<i class="fa-solid fa-check"></i>',
    '✓': '<i class="fa-solid fa-check"></i>',
    '💬': '<i class="fa-solid fa-comment"></i>',
    '📅': '<i class="fa-solid fa-calendar"></i>',
    '🔗': '<i class="fa-solid fa-link"></i>',
    '💰': '<i class="fa-solid fa-coins"></i>',
    '👥': '<i class="fa-solid fa-users"></i>',
}

variables_to_wrap = [
    r'\{\{\s*game\.icon\s*\}\}',
    r'\{\{\s*t\.game_icon\s*\}\}',
    r'\{\{\s*tournament\.game_icon\s*\}\}',
    r'\{\{\s*m\.game_icon\s*\}\}',
    r'\{\{\s*match\.game_icon\s*\}\}',
    r'\{\{\s*act\.icon\s*\}\}'
]

def wrap_icon_variable(match):
    var = match.group(0)
    return f'<i class="{var}"></i>'

updated_files = []

for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception as e:
                # fallback to cp1252
                try:
                    with open(filepath, 'r', encoding='cp1252') as f:
                        content = f.read()
                except Exception as e:
                    print(f"Skipping {filepath} due to read error: {e}")
                    continue

            original = content

            for pattern in variables_to_wrap:
                content = re.sub(pattern, wrap_icon_variable, content)

            content = re.sub(r'<i class="<i class="(\{\{.*?\}\})"></i>"></i>', r'<i class="\1"></i>', content)

            for emoji, replacement in emoji_map.items():
                content = content.replace(emoji, replacement)

            if content != original:
                try:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)
                    updated_files.append(filepath)
                except Exception as e:
                    print(f"Failed to write {filepath}: {e}")

with open('robust_log.txt', 'w', encoding='utf-8') as log_file:
    log_file.write(f"Updated {len(updated_files)} files:\n")
    for f in updated_files:
        log_file.write(f"{f}\n")
