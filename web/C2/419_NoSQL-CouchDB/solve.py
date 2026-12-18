import requests

TARGET = 'http://localhost:8080'

res = requests.post(TARGET + '/auth', json={'uid': '_all_docs'})
print(res.text)