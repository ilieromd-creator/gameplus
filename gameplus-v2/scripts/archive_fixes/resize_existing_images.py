import os
from PIL import Image

dir_path = os.path.join(os.path.dirname(__file__), 'app', 'static', 'games')

if os.path.exists(dir_path):
    for filename in os.listdir(dir_path):
        if filename.endswith('.png') and not filename.endswith('-400.png'):
            file_path = os.path.join(dir_path, filename)
            try:
                img = Image.open(file_path)
                
                # Creăm versiunea de 400px pentru mobil
                img_400 = img.copy()
                img_400.thumbnail((400, 300))
                img_400.save(file_path.replace('.png', '-400.png'), "PNG")
                
                # Salvăm/suprascriem și versiunea de 800px
                img.thumbnail((800, 600))
                img.save(file_path, "PNG")
                
                print(f"Redimensionat: {filename} (400px & 800px)")
            except Exception as e:
                print(f"Eroare la {filename}: {e}")
else:
    print(f"Directorul nu există: {dir_path}")

print("Operațiune finalizată!")
