import os
import shutil

# Paths to generated images for new games
images = {
    'lol': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\lol_banner_1778863280254.png',
    'apex': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\apex_banner_1778863302220.png',
    'fortnite': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\fortnite_banner_1778863319828.png'
}

dest_dir = r'c:\Users\fplam\.gemini\antigravity\scratch\gameplus-v2\app\static\games'

if not os.path.exists(dest_dir):
    os.makedirs(dest_dir)
    print(f"Created directory: {dest_dir}")

for slug, src in images.items():
    if os.path.exists(src):
        dest = os.path.join(dest_dir, f"{slug}.png")
        shutil.copy(src, dest)
        print(f"Copied {src} to {dest}")
    else:
        print(f"Source file not found: {src}")

print("Done!")
