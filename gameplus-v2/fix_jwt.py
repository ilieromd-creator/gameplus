import os

filepath = r"C:\Users\tinek\Desktop\gameplus-v2\app\api\routes.py"

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace("from flask_jwt_extended import jwt_required, get_jwt_identity\n", "")
content = content.replace("@jwt_required()\n", "")
content = content.replace("get_jwt_identity()", "request.json.get('uid') or request.json.get('owner_id')")

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed routes.py")
