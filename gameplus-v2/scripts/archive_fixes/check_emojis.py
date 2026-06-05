import os

template_dir = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates'

emojis = ['🏢', '🏆', '⚔️', '🎮', '📊', '🎲', '⚙️', '🎯', '⚡', '🛡️', '⚽', '🔫', '🏃', '🏰', '📱', '👑', '🏎️', '⭐', '🔥', '🔒', '✅', '✓', '💬', '📅', '🔗', '💰', '👥', '👋', '🥇', '🥈', '🥉', '🏁', '🚀', '✏️']

found_files = []

for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                try:
                    with open(filepath, 'r', encoding='cp1252') as f:
                        content = f.read()
                except:
                    continue
            except:
                continue

            found = [e for e in emojis if e in content]
            if found:
                found_files.append(f"{filepath}: {', '.join(found)}")

with open('C:\\Users\\tinek\\.gemini\\antigravity\\scratch\\gameplus-v2\\emoji_report.txt', 'w', encoding='utf-8') as f:
    if found_files:
        f.write('\n'.join(found_files))
    else:
        f.write('NO EMOJIS FOUND')
