import os
import re

emojis_to_fa = {
    '🏆': '<i class="fa-solid fa-trophy"></i>',
    '✅': '<i class="fa-solid fa-check"></i>',
    '⚡': '<i class="fa-solid fa-bolt"></i>',
    '🏁': '<i class="fa-solid fa-flag-checkered"></i>',
    '🎯': '<i class="fa-solid fa-bullseye"></i>',
    '✏️': '<i class="fa-solid fa-pencil"></i>',
    '🚀': '<i class="fa-solid fa-rocket"></i>',
    '🥇': '<i class="fa-solid fa-medal"></i>',
    '🥈': '<i class="fa-solid fa-medal" style="color: silver;"></i>',
    '🥉': '<i class="fa-solid fa-medal" style="color: #cd7f32;"></i>',
    '💰': '<i class="fa-solid fa-coins"></i>',
    '👥': '<i class="fa-solid fa-users"></i>',
    '🏢': '<i class="fa-solid fa-building"></i>',
    '⚔️': '<i class="fa-solid fa-crosshairs"></i>',
    '🎲': '<i class="fa-solid fa-dice"></i>',
    '🎮': '<i class="fa-solid fa-gamepad"></i>',
    '📊': '<i class="fa-solid fa-chart-simple"></i>',
    '⚙️': '<i class="fa-solid fa-gear"></i>',
    '🛡️': '<i class="fa-solid fa-shield"></i>',
    '⚽': '<i class="fa-solid fa-futbol"></i>',
    '🔫': '<i class="fa-solid fa-gun"></i>',
    '🏃': '<i class="fa-solid fa-person-running"></i>',
    '🏰': '<i class="fa-solid fa-chess-rook"></i>',
    '📱': '<i class="fa-solid fa-mobile-screen"></i>',
    '👑': '<i class="fa-solid fa-crown"></i>',
    '🏎️': '<i class="fa-solid fa-car"></i>',
    '⭐': '<i class="fa-solid fa-star"></i>',
    '🔥': '<i class="fa-solid fa-fire"></i>',
    '🔒': '<i class="fa-solid fa-lock"></i>',
    '💬': '<i class="fa-solid fa-comment"></i>',
    '📅': '<i class="fa-solid fa-calendar"></i>',
    '🔗': '<i class="fa-solid fa-link"></i>',
    '👋': '<i class="fa-solid fa-hand-wave"></i>',
    '📢': '<i class="fa-solid fa-bullhorn"></i>',
    '🔍': '<i class="fa-solid fa-magnifying-glass"></i>',
    '📍': '<i class="fa-solid fa-location-dot"></i>',
    '🌍': '<i class="fa-solid fa-earth-americas"></i>',
    '📋': '<i class="fa-solid fa-clipboard"></i>',
    '📖': '<i class="fa-solid fa-book"></i>',
    '⏳': '<i class="fa-solid fa-hourglass-half"></i>',
    '📺': '<i class="fa-solid fa-tv"></i>',
    '🗳️': '<i class="fa-solid fa-check-to-slot"></i>',
    '🚨': '<i class="fa-solid fa-triangle-exclamation"></i>',
    '🤝': '<i class="fa-solid fa-handshake"></i>',
    '📝': '<i class="fa-solid fa-file-pen"></i>',
    '🐉': '<i class="fa-solid fa-dragon"></i>',
    '🐺': '<i class="fa-solid fa-paw"></i>',
    '🎥': '<i class="fa-solid fa-video"></i>',
    '✨': '<i class="fa-solid fa-sparkles"></i>'
}

templates_dir = r"C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates"

for root, dirs, files in os.walk(templates_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = content
                for emoji, fa_icon in emojis_to_fa.items():
                    new_content = new_content.replace(emoji, fa_icon)
                
                if new_content != content:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"Updated {filepath}")
            except Exception as e:
                print(f"Error processing {filepath}: {e}")
