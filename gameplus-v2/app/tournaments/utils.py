import os
import secrets
from flask import current_app
from PIL import Image

def save_tournament_file(form_file, folder='logos', size=(300, 300)):
    random_hex = secrets.token_hex(8)
    picture_fn = random_hex + '.webp'
    
    # Create the directory if it doesn't exist
    target_path = os.path.join(current_app.root_path, 'static', 'tournament_pics', folder)
    if not os.path.exists(target_path):
        os.makedirs(target_path)
        
    picture_path = os.path.join(target_path, picture_fn)

    # Resize image
    i = Image.open(form_file)
    
    if i.mode in ('RGBA', 'LA') or (i.mode == 'P' and 'transparency' in i.info):
        i = i.convert('RGBA')
    elif i.mode != 'RGB':
        i = i.convert('RGB')
        
    i.thumbnail(size)
    i.save(picture_path, 'WEBP', quality=85)

    return picture_fn
