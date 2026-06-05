import os
import secrets
from flask import current_app
from PIL import Image

def save_picture(form_picture):
    random_hex = secrets.token_hex(8)
    picture_fn = random_hex + '.webp'
    
    # Create the directory if it doesn't exist
    team_pics_path = os.path.join(current_app.root_path, 'static', 'team_pics')
    if not os.path.exists(team_pics_path):
        os.makedirs(team_pics_path)
        
    picture_path = os.path.join(team_pics_path, picture_fn)

    # Resize image to save space
    output_size = (250, 250)
    i = Image.open(form_picture)
    
    if i.mode in ('RGBA', 'LA') or (i.mode == 'P' and 'transparency' in i.info):
        i = i.convert('RGBA')
    elif i.mode != 'RGB':
        i = i.convert('RGB')
        
    i.thumbnail(output_size)
    i.save(picture_path, 'WEBP', quality=85)
    return picture_fn

def save_sponsor_banner(form_picture):
    random_hex = secrets.token_hex(8)
    picture_fn = random_hex + '.webp'
    
    path = os.path.join(current_app.root_path, 'static', 'team_pics', 'sponsors')
    if not os.path.exists(path):
        os.makedirs(path)
        
    picture_path = os.path.join(path, picture_fn)

    output_size = (600, 200)
    i = Image.open(form_picture)
    
    if i.mode in ('RGBA', 'LA') or (i.mode == 'P' and 'transparency' in i.info):
        i = i.convert('RGBA')
    elif i.mode != 'RGB':
        i = i.convert('RGB')
        
    i.thumbnail(output_size)
    i.save(picture_path, 'WEBP', quality=85)
    return picture_fn

def save_org_file(form_picture, output_size=(600, 200)):
    random_hex = secrets.token_hex(8)
    picture_fn = random_hex + '.webp'
    
    path = os.path.join(current_app.root_path, 'static', 'org_pics')
    if not os.path.exists(path):
        os.makedirs(path)
        
    picture_path = os.path.join(path, picture_fn)

    i = Image.open(form_picture)
    
    if i.mode in ('RGBA', 'LA') or (i.mode == 'P' and 'transparency' in i.info):
        i = i.convert('RGBA')
    elif i.mode != 'RGB':
        i = i.convert('RGB')
        
    i.thumbnail(output_size)
    i.save(picture_path, 'WEBP', quality=85)

    return picture_fn
