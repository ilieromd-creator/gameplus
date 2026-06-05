import re

with open('app/models.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add index=True to foreign keys
def add_index_fk(match):
    line = match.group(0)
    if 'index=' not in line:
        # insert index=True before nullable= or default= or at the end of args
        if 'nullable=' in line:
            return line.replace('nullable=', 'index=True, nullable=')
        elif 'default=' in line:
            return line.replace('default=', 'index=True, default=')
        else:
            return line.replace(')', ', index=True)')
    return line

# Also add index=True to status, is_read, created_at
def add_index_common(match):
    line = match.group(0)
    if 'index=' not in line:
        if 'default=' in line:
            return line.replace('default=', 'index=True, default=')
        else:
            return line.replace(')', ', index=True)')
    return line

# Add index=True to db.ForeignKey columns
content = re.sub(r'db\.Column\(.*?db\.ForeignKey.*?\)', add_index_fk, content)

# Add index=True to status, is_read, created_at
content = re.sub(r'status\s*=\s*db\.Column\(.*?\)', add_index_common, content)
content = re.sub(r'is_read\s*=\s*db\.Column\(.*?\)', add_index_common, content)
content = re.sub(r'created_at\s*=\s*db\.Column\(.*?\)', add_index_common, content)

with open('app/models.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("Done patching models.py")
