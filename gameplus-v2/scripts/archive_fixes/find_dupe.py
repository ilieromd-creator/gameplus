import os

app_dir = "C:/Users/tinek/.gemini/antigravity/scratch/gameplus-v2/app"
for root, dirs, files in os.walk(app_dir):
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                for i, line in enumerate(lines):
                    if 'def send_message' in line:
                        print(f"{path}:{i+1}:{line.strip()}")
