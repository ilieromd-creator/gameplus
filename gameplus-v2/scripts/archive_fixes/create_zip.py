import os
import zipfile

def zipdir(path, ziph):
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in ['.git', '.venv', '__pycache__', 'instance', 'node_modules']]
        for file in files:
            if file in ['.env', 'ftp_upload.py', 'zip_and_upload.py', 'db_location.txt'] or file.endswith('.pyc') or file.endswith('.zip'):
                continue
            file_path = os.path.join(root, file)
            ziph.write(file_path, os.path.relpath(file_path, path))

print("Zipping files...")
zipf = zipfile.ZipFile('update.zip', 'w', zipfile.ZIP_DEFLATED)
zipdir('.', zipf)
zipf.close()
print("Zip created: update.zip")
