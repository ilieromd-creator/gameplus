with open('app/templates/profile.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Make replacements for the inventory tab
content = content.replace(
    'minmax(180px, 1fr)',
    'minmax(110px, 1fr)'
)
content = content.replace(
    'padding: 15px; text-align: center;',
    'padding: 10px; text-align: center;'
)
content = content.replace(
    'width: 50px; height: 50px; border-radius: 12px;',
    'width: 32px; height: 32px; border-radius: 8px;'
)
content = content.replace(
    'font-size: 24px; color: {{ item.color }}; margin: 0 auto 10px;',
    'font-size: 16px; color: {{ item.color }}; margin: 0 auto 8px;'
)
content = content.replace(
    'font-weight: 800; font-size: 14px; margin-bottom: 5px;',
    'font-weight: 800; font-size: 11px; margin-bottom: 5px;'
)
content = content.replace(
    'btn-sm" style="width: 100%; border-radius: 100px; padding: 5px;',
    'btn-sm" style="width: 100%; border-radius: 100px; padding: 2px 5px; font-size: 10px;'
)
content = content.replace(
    'border: 1px solid rgba(52, 211, 153, 0.5);">Echipat',
    'border: 1px solid rgba(52, 211, 153, 0.5); padding: 2px 5px; font-size: 10px;">Echipat'
)

with open('app/templates/profile.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Cards miniaturized')
