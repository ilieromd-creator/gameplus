import urllib.request
import zipfile
import os
import shutil

url = "https://github.com/lipis/flag-icons/archive/refs/heads/main.zip"
zip_path = "flags.zip"
extract_dir = "flags_temp"
target_dir = os.path.join("app", "static", "flags")

print("Downloading flag icons...")
urllib.request.urlretrieve(url, zip_path)

print("Extracting...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(extract_dir)

print("Moving SVGs to static folder...")
if os.path.exists(target_dir):
    shutil.rmtree(target_dir)
os.makedirs(target_dir)

# the path inside zip is flag-icons-main/flags/4x3
svg_dir = os.path.join(extract_dir, "flag-icons-main", "flags", "4x3")

for filename in os.listdir(svg_dir):
    if filename.endswith(".svg"):
        shutil.copy(os.path.join(svg_dir, filename), os.path.join(target_dir, filename))

print(f"Copied {len(os.listdir(target_dir))} flags to {target_dir}")

# Cleanup
os.remove(zip_path)
shutil.rmtree(extract_dir)
print("Done! You can now use flags like /static/flags/md.svg")
