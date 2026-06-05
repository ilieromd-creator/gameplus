import requests
res = requests.post('http://127.0.0.1:5005/api/v1/shop/equip', json={'uid': 1, 'item_id': 'theme_eafc'})
print(res.status_code)
print(res.text)
