with open('app/templates/teams/detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('        <div>\n          <div style="display: flex; justify-content: flex-start', '        <div style="margin-top: 40px;">\n          <div style="display: flex; justify-content: flex-start')

with open('app/templates/teams/detail.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Added margin")
