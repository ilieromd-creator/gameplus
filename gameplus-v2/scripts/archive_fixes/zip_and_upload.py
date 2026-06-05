import os
import zipfile
import urllib.request
import json
import ssl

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

print("Uploading to gofile...")
try:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request('https://api.gofile.io/servers')
    req.add_header('User-Agent', 'Mozilla/5.0')
    response = urllib.request.urlopen(req, context=ctx)
    server_info = json.loads(response.read().decode('utf-8'))
    server = server_info['data']['servers'][0]['name']

    import subprocess
    cmd = ['curl', '-F', 'file=@update.zip', f'https://{server}.gofile.io/contents/uploadfile']
    result = subprocess.run(cmd, capture_output=True, text=True)
    out = json.loads(result.stdout)
    if out['status'] == 'ok':
        download_page = out['data']['downloadPage']
        print(f"\\nSUCCESS! File uploaded to: {download_page}")
        
        # We need the direct link. Gofile requires a session to download directly, 
        # so we will use the download page link and curl it in bash later or just use transfer.sh again?
        # Actually gofile direct links are hard. Let's use file.io instead since we know how it works with curl now.
except Exception as e:
    print(f"Error: {e}")
