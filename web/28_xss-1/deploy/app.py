#!/usr/bin/python3
from flask import Flask, request, render_template
from selenium import webdriver                          # 코드로 크롬 브라우저를 조종하는 도구 (= 봇)
from selenium.webdriver.chrome.service import Service
import urllib
import os

app = Flask(__name__)
app.secret_key = os.urandom(32)

try:
    FLAG = open("./flag.txt", "r").read()   # 서버에 있는 flag 읽기
except:
    FLAG = "[**FLAG**]"


# 봇이 url 페이지를 직접 열어 보는 함수
def read_url(url, cookie={"name": "name", "value": "value"}):
    cookie.update({"domain": "127.0.0.1"})  # 이 쿠키는 127.0.0.1(서버 자기 자신) 사이트용
    driver = None
    try:
        service = Service(executable_path="/usr/local/bin/chromedriver")
        options = webdriver.ChromeOptions()
        options.binary_location = "/usr/bin/google-chrome"
        for _ in [
            "headless",              # 화면 없이 크롬 실행
            "window-size=1920x1080",
            "disable-gpu",
            "no-sandbox",
            "disable-dev-shm-usage",
        ]:
            options.add_argument(_)
        driver = webdriver.Chrome(service=service, options=options)  # 봇 크롬 켜기
        driver.implicitly_wait(3)
        driver.set_page_load_timeout(3)     # 페이지가 3초 안에 안 뜨면 실패
        driver.get("http://127.0.0.1:8000/")  # 먼저 메인 페이지를 열고 (쿠키를 넣으려면 그 사이트에 있어야 함)
        driver.add_cookie(cookie) # 봇이 쿠키를 local에서 가져옴
        # ↑ 보충: 서버가 넘겨준 쿠키(flag 시도 땐 flag 쿠키)를 봇 브라우저에 "심는" 단계예요
        driver.get(url)                     # 그 쿠키를 가진 채로 url 페이지를 열어요 → 페이지 안 스크립트가 여기서 실행됨
    except Exception as e:
        # return str(e)
        return False                        # 중간에 에러 나면 실패
    finally:
        if driver is not None:
            driver.quit()                   # 봇 크롬 끄기
    return True                             # 끝까지 열었으면 성공


# 내가 보낸 param을 /vuln 주소에 붙여서 봇에게 열게 함
def check_xss(param, cookie={"name": "name", "value": "value"}):
    url = f"http://127.0.0.1:8000/vuln?param={urllib.parse.quote(param)}"  # quote: 주소에 넣을 수 있게 특수문자 변환
    return read_url(url, cookie)


@app.route("/")
def index():
    return render_template("index.html")    # 메인 페이지


@app.route("/vuln")
def vuln():
    param = request.args.get("param", "")   # 주소의 ?param= 값
    return param                             # 아무 검사 없이 그대로 HTML로 돌려줌 → 태그·스크립트도 그대로 동작


@app.route("/flag", methods=["GET", "POST"])
def flag():
    if request.method == "GET": # get 메서드여야 함
        # ↑ 보충: GET은 입력 폼 화면만 보여줘요. 실제로 봇을 움직이는 건 아래 POST 쪽이에요
        return render_template("flag.html")
    elif request.method == "POST":
        param = request.form.get("param")   # 폼에 입력한 값
        # 봇에게 flag 쿠키를 들려서 /vuln?param=입력값 을 열게 함
        if not check_xss(param, {"name": "flag", "value": FLAG.strip()}):
            return (원본 그대로: "wrong??" 알림 띄우고 뒤로가기)   # 봇이 실패하면

        return (원본 그대로: "good" 알림 띄우고 뒤로가기)            # 봇이 성공하면 (flag는 안 알려줌)


memo_text = ""   # 메모를 계속 쌓아 두는 변수 (서버가 켜져 있는 동안 유지)


@app.route("/memo")
def memo():
    global memo_text
    text = request.args.get("memo", "")     # 주소의 ?memo= 값
    memo_text += text + "\n"                # 받은 글자를 메모에 계속 덧붙여 저장
    return render_template("memo.html", memo=memo_text)  # 지금까지 쌓인 메모를 보여줌 (누가 남겼든)


app.run(host="0.0.0.0", port=8000)