import os
import zipfile

def zipdir(path, ziph):
    for root, dirs, files in os.walk(path):
        # Exclude directories
        dirs[:] = [d for d in dirs if d not in ['.venv', 'venv', 'node_modules', '.git', '__pycache__', 'instance']]
        for file in files:
            if file.endswith('.pyc') or file.endswith('.db') or file == 'gameplus-backend.zip' or file == 'zipper.py':
                continue
            file_path = os.path.join(root, file)
            arcname = os.path.relpath(file_path, path)
            ziph.write(file_path, arcname)

with zipfile.ZipFile('gameplus-backend.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
    zipdir('.', zipf)
print("Zip creation completed successfully!")
