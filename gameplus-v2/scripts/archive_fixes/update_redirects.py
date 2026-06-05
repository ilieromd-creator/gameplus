import sys
with open('app/shop/routes.py', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace("return redirect(url_for('shop.index'))", "return redirect(request.referrer or url_for('shop.index'))")
with open('app/shop/routes.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Redirects updated.')
