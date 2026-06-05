import os
import shutil

images = {
    'efootball': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\efootball_banner_1778863435707.png',
    'efootball_mobile': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\efootball_mobile_banner_1778863453754.png',
    'pubg_mobile': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\pubg_mobile_banner_1778863471141.png',
    'clash_royale': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\clash_royale_banner_1778863486703.png',
    'rocket_league': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\rocket_league_banner_1778863502073.png',
    'brawl_stars': r'C:\Users\fplam\.gemini\antigravity\brain\8234bd4f-298e-4ee9-a66f-9ecdf8b0577b\brawl_stars_banner_1778863520890.png'
}

dest_dir = r'c:\Users\fplam\.gemini\antigravity\scratch\gameplus-v2\app\static\games'

if not os.path.exists(dest_dir):
    os.makedirs(dest_dir)

for slug, src in images.items():
    if os.path.exists(src):
        dest = os.path.join(dest_dir, f"{slug}.png")
        shutil.copy(src, dest)
        print(f"Copiat {slug}")
    else:
        print(f"Sursa nu a fost găsită: {src}")

print("Gata!")
