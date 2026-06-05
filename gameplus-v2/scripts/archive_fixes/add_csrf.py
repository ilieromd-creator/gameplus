import os
import re

template_dir = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\templates'
form_pattern = re.compile(r'(<form[^>]*method=["\']POST["\'][^>]*>)', re.IGNORECASE)
csrf_input = '<input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>'

updated_files = []

for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            original = content
            
            # Check if this file has a form with method="POST"
            if 'method="POST"' in content or "method='POST'" in content:
                # We want to replace <form method="POST"...> with <form method="POST"...>\n <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>
                # But only if it's not already there.
                
                # Split by forms to handle multiple forms in one file
                parts = form_pattern.split(content)
                # parts[0] is text before first form tag
                # parts[1] is the first form tag
                # parts[2] is the text after first form tag, until next form tag
                # etc.
                
                new_content = parts[0]
                for i in range(1, len(parts), 2):
                    form_tag = parts[i]
                    after_tag = parts[i+1]
                    
                    if 'name="csrf_token"' not in after_tag[:200]: # Look ahead a bit to avoid adding it twice
                        new_content += form_tag + f'\n        {csrf_input}' + after_tag
                    else:
                        new_content += form_tag + after_tag
                        
                if new_content != original:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    updated_files.append(filepath)

print(f"Updated {len(updated_files)} files.")
