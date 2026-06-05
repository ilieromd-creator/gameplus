import json
import os
import re

log_file = r"C:\Users\tinek\.gemini\antigravity\brain\12857ce6-9b6e-47a1-90af-9300eeb7fa26\.system_generated\logs\transcript.jsonl"
out_dir = r"C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\history"
os.makedirs(out_dir, exist_ok=True)

v = 1
try:
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                data = json.loads(line)
                if 'tool_calls' in data:
                    for tc in data['tool_calls']:
                        if tc.get('name') == 'default_api:write_to_file' and 'profile.html' in tc.get('arguments', {}).get('TargetFile', ''):
                            code = tc['arguments']['CodeContent']
                            with open(f"{out_dir}/profile_write_v{v}.html", 'w', encoding='utf-8') as out:
                                out.write(code)
                            v += 1
                        elif tc.get('name') == 'default_api:replace_file_content' and 'profile.html' in tc.get('arguments', {}).get('TargetFile', ''):
                            rep = tc['arguments']['ReplacementContent']
                            with open(f"{out_dir}/profile_replace_v{v}.html", 'w', encoding='utf-8') as out:
                                out.write(rep)
                            v += 1
                
                # Check model output for view_file responses
                if data.get('source') == 'SYSTEM' and data.get('type') == 'TOOL_RESPONSE':
                    content = data.get('content', '')
                    if 'File Path: `file:///' in content and 'profile.html' in content and 'Total Lines:' in content:
                        with open(f"{out_dir}/profile_view_v{v}.html", 'w', encoding='utf-8') as out:
                            out.write(content)
                        v += 1
            except Exception as e:
                pass
    print(f"Extracted {v-1} versions.")
except Exception as e:
    print(f"Error: {e}")
