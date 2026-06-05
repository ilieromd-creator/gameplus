import zipfile
with zipfile.ZipFile('gameplus-backend.zip', 'r') as zip_ref:
    zip_ref.extractall('.')
print('Extracted successfully!')
