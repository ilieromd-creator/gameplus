import os
import re

found = []
for root, dirs, files in os.walk('app'):
    for file in files:
        if file.endswith('.py') or file.endswith('.html'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception:
                continue
            
            # Find any emoji that is not ASCII
            emojis = re.findall(r'[^\x00-\x7F]+', content)
            if emojis:
                found.append(f"{filepath}: {''.join(set(emojis))}")

with open('search_results.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(found))
