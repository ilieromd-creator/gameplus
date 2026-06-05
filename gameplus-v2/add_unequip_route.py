import sys

with open('app/shop/routes.py', 'r', encoding='utf-8') as f:
    content = f.read()

new_route = """
@shop.route('/unequip_item/<item_id>', methods=['POST'])
@login_required
def unequip_item_action(item_id):
    from flask import request
    item = next((i for i in SHOP_ITEMS if i['id'] == item_id), None)
    if not item:
        flash('Obiectul nu a fost găsit.', 'danger')
        return redirect(request.referrer or url_for('shop.index'))

    if item['type'] == 'profile_color': current_user.profile_color = ''
    elif item['type'] == 'profile_font': current_user.profile_font = ''
    elif item['type'] == 'site_font': current_user.site_font = ''
    elif item['type'] == 'profile_animation': current_user.profile_animation = ''
    elif item['type'] == 'profile_frame': current_user.profile_frame = ''
    elif item['type'] == 'profile_banner_style': current_user.profile_banner_style = ''
    elif item['type'] == 'banner_frame': current_user.banner_frame = ''
    
    from app import db
    db.session.commit()
    flash(f'Ai dezactivat: {item["name"]}', 'success')
    return redirect(request.referrer or url_for('shop.index'))
"""

if 'unequip_item_action' not in content:
    with open('app/shop/routes.py', 'a', encoding='utf-8') as f:
        f.write(new_route)
    print('Added unequip_item_action.')
