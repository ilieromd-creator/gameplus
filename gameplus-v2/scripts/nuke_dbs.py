import os

root_dir = r"C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2"
deleted = []
for root, dirs, files in os.walk(root_dir):
    # Skip venv to avoid deleting random pip db files if any
    if '.venv' in root:
        continue
    for f in files:
        if f.endswith('.db'):
            path = os.path.join(root, f)
            try:
                os.remove(path)
                deleted.append(path)
            except Exception as e:
                deleted.append(f"FAILED {path}: {e}")

with open(os.path.join(root_dir, "deleted_dbs.txt"), "w") as out:
    if deleted:
        out.write("\n".join(deleted))
    else:
        out.write("No DB files found.")
