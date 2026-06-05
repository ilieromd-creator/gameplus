with open('found_dbs.txt', 'r', encoding='utf-16le') as f:
    text = f.read()
with open('found_dbs_utf8.txt', 'w', encoding='utf-8') as f:
    f.write(text)
