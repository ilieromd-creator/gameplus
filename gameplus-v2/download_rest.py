import os
import urllib.request

img_dir = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\static\img\games'
os.makedirs(img_dir, exist_ok=True)

banners = {
    'valorant.jpg': 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b0/Valorant_logo_-_pink_color_version.svg/1200px-Valorant_logo_-_pink_color_version.svg.png',
    'lol.jpg': 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d8/League_of_Legends_2019_vector.svg/1200px-League_of_Legends_2019_vector.svg.png',
    'fortnite.jpg': 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0e/FortniteLogo.svg/1200px-FortniteLogo.svg.png',
    'clash_royale.jpg': 'https://upload.wikimedia.org/wikipedia/en/b/b3/Clash_Royale_Logo.png',
    'brawl_stars.jpg': 'https://upload.wikimedia.org/wikipedia/en/thumb/4/4e/Brawl_Stars_logo.svg/1200px-Brawl_Stars_logo.svg.png'
}

req_headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8'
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

print("Terminat de descarcat restul bannerelor!")
