import os
import urllib.request

img_dir = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\static\img\games'
os.makedirs(img_dir, exist_ok=True)

banners = {
    'cs2.jpg': 'https://cdn.akamai.steamstatic.com/steam/apps/730/header.jpg',
    'pubg.jpg': 'https://cdn.akamai.steamstatic.com/steam/apps/578080/header.jpg',
    'dota2.jpg': 'https://cdn.akamai.steamstatic.com/steam/apps/570/header.jpg',
    'apex.jpg': 'https://cdn.akamai.steamstatic.com/steam/apps/1172470/header.jpg',
    'efootball.jpg': 'https://cdn.akamai.steamstatic.com/steam/apps/1665460/header.jpg',
    'fc24.jpg': 'https://cdn.akamai.steamstatic.com/steam/apps/2195250/header.jpg',
    'valorant.jpg': 'https://images.contentstack.io/v3/assets/bltb6530b271fddd0b1/blt727f7a75abf11fc8/64be8727187121774dcd426e/VALORANT_EP7_A1_KeyArt_1920x1080_NoText.jpg',
    'lol.jpg': 'https://images.contentstack.io/v3/assets/blt731acb42bb3d1659/blt90e1f7484df7b494/5f3192080f5ec85d564bb1de/10_16_Patch_Notes_Header_Image.jpg',
    'fortnite.jpg': 'https://cdn2.unrealengine.com/1110-s30-keyart-egs-launcher-1920x1080-1920x1080-606d0ba419cc.jpg',
    'clash_royale.jpg': 'https://cdn.supercell.com/supercell.com/210323062758/supercell.com/files/games_thumbnail_clashroyale.jpg',
    'brawl_stars.jpg': 'https://cdn.supercell.com/supercell.com/210323062758/supercell.com/files/games_thumbnail_brawlstars.jpg',
    'rocket_league.jpg': 'https://cdn2.unrealengine.com/egs-rocketleague-psyonixllc-s1-2560x1440-1a133f81e3a6.jpg'
}

req_headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

for filename, url in banners.items():
    filepath = os.path.join(img_dir, filename)
    try:
        req = urllib.request.Request(url, headers=req_headers)
        with urllib.request.urlopen(req) as response:
            with open(filepath, 'wb') as out_file:
                out_file.write(response.read())
        print(f"Descarcat cu succes: {filename}")
    except Exception as e:
        print(f"Eroare la descarcare {filename} ({url}): {e}")

print("Terminat de descarcat bannerele!")
