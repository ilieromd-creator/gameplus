import os
import shutil

# Paths to generated images
images = {
    'cs2': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\cs2_banner_1778856858568.png',
    'valorant': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\valorant_banner_1778856886015.png',
    'pubg': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\pubg_banner_1778856920752.png',
    'dota2': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\dota2_banner_1778856938056.png',
    'fc26': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\fc26_banner_1778856951334.png'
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
