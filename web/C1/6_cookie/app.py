#!/usr/bin/python3
from flask import Flask, request, render_template, make_response, redirect, url_for
# ▶ Flask = 파이썬으로 웹서버 만드는 도구. request = 들어온 요청(쿠키, 폼 등) 읽기

app = Flask(__name__)   # ▶ 웹서버 앱 만들기

try:
    FLAG = open('./flag.txt', 'r').read()   # ▶ 플래그 파일 읽기
except:
    FLAG = '[**FLAG**]'                      # ▶ 파일 없으면(로컬) 가짜 값

users = {
    'guest': 'guest',   # ▶ 아이디 guest / 비번 guest → 누구나 로그인 가능
    'admin': FLAG       # ▶ admin 비번 = 플래그 그 자체 → 알 수 없음
}

@app.route('/')   # ▶ 메인 페이지
def index():
    username = request.cookies.get('username', None)
    # ▶ ⭐ 브라우저가 보낸 "쿠키" 중 username 값을 읽음. 없으면 None
    if username:
        return render_template('index.html', text=f'Hello {username}, {"flag is " + FLAG if username == "admin" else "you are not admin"}') # 1. admin 이여야 함
        # ▶ 쿠키의 username이 "admin"이면 플래그를 보여 줌, 아니면 "you are not admin"
    return render_template('index.html')   # ▶ 쿠키 없으면 그냥 기본 화면

@app.route('/login', methods=['GET', 'POST'])   # ▶ 로그인 페이지
def login():
    if request.method == 'GET':
        return render_template('login.html')    # ▶ 로그인 폼 보여 주기
    elif request.method == 'POST':
        username = request.form.get('username')   # ▶ 입력한 아이디
        password = request.form.get('password')   # ▶ 입력한 비번
        try:
            pw = users[username]                  # ▶ users에서 그 아이디의 진짜 비번 꺼내기
        except:
            return '＜script＞alert("not found user");history.go(-1);＜/script＞'   # ▶ 없는 아이디
        if pw == password:                        # ▶ 비번 맞으면
            resp = make_response(redirect(url_for('index')) ) # index 로 redirect
            resp.set_cookie('username', username)
            # ▶ ⭐ 로그인 성공 표시로 쿠키에 username=아이디 를 "그대로" 저장
            return resp 
        return '＜script＞alert("wrong password");history.go(-1);＜/script＞'   # ▶ 비번 틀림

app.run(host='0.0.0.0', port=8000)   # ▶ 8000번 포트로 서버 실행