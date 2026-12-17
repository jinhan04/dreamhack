#!/usr/bin/python3
# Flask: 파이썬으로 웹사이트를 만드는 도구
from flask import Flask, request, render_template, make_response, redirect, url_for

app = Flask(__name__)  # 웹 서버(앱) 하나를 만든다

try:
    FLAG = open('./flag.txt', 'r').read()  # 서버에 있는 flag.txt를 읽어서 FLAG에 저장 (우리가 얻어야 할 목표!)
except:
    FLAG = '[**FLAG**]'  # 파일이 없으면(내 컴퓨터에서 테스트할 때) 가짜 값 사용

# 아이디: 비밀번호 목록
users = {
    'guest': 'guest',      # 아이디 guest / 비번 guest → 우리가 로그인할 수 있는 계정
    'user': 'user1234',    # 아이디 user / 비번 user1234
    'admin': FLAG          # admin의 비번이 곧 FLAG → 비번을 알아내는 건 사실상 불가능
}


# this is our session storage
# 세션 저장소: "세션ID(긴 랜덤 문자열) : 아이디" 형태로 저장하는 사전(dict)
# 예) { 'a3f9...': 'guest', '7bc1...': 'admin' }
# → 서버는 이 표를 보고 "이 세션ID를 가진 사람은 누구다"라고 판단한다
session_storage = {
}


@app.route('/')  # 메인 페이지 ( http://주소/ )
def index():
    # 브라우저가 보낸 쿠키 중 'sessionid' 값을 꺼낸다 (없으면 None)
    # ★ 쿠키는 내 브라우저에 저장된 값 → 사용자가 직접 바꿀 수 있다
    session_id = request.cookies.get('sessionid', None)
    try:
        # get username from session_storage
        # 세션 저장소에서 그 세션ID에 해당하는 아이디를 찾는다
        username = session_storage[session_id]
    except KeyError:
        # 저장소에 없는 세션ID면 그냥 기본 페이지만 보여준다
        return render_template('index.html')

    # 찾은 아이디가 'admin'이면 FLAG를 보여주고, 아니면 "you are not admin"
    # ★ 핵심: 서버는 비번을 다시 확인하지 않고 "세션ID → 아이디"만 보고 admin인지 판단한다
    return render_template('index.html', text=f'Hello {username}, {"flag is " + FLAG if username == "admin" else "you are not admin"}')


@app.route('/login', methods=['GET', 'POST'])  # 로그인 페이지
def login():
    if request.method == 'GET':
        # 그냥 접속하면 로그인 화면을 보여준다
        return render_template('login.html')
    elif request.method == 'POST':
        # 로그인 버튼을 누르면 입력한 아이디/비번을 받는다
        username = request.form.get('username')
        password = request.form.get('password')
        try:
            # you cannot know admin's pw
            # users 목록에서 그 아이디의 진짜 비번을 꺼낸다
            pw = users[username]
        except:
            # 없는 아이디면 "not found user" 경고창 띄우고 뒤로 가기
            return '[script]alert("not found user");history.go(-1);[/script]'
        if pw == password:
            # 비번이 맞으면 로그인 성공
            resp = make_response(redirect(url_for('index')))  # 메인 페이지로 이동시키는 응답 준비
            session_id = os.urandom(32).hex()   # 랜덤 세션ID 생성 (64글자, 추측 불가능)
            session_storage[session_id] = username  # 저장소에 "세션ID: 아이디" 기록
            resp.set_cookie('sessionid', session_id)  # 내 브라우저 쿠키에 세션ID 저장
            return resp
        # 비번이 틀리면 "wrong password" 경고창 띄우고 뒤로 가기
        return '[script]alert("wrong password");history.go(-1);[/script]'


@app.route('/admin')  # 관리자 페이지 ( http://주소/admin )
def admin():
    # developer's note: review below commented code and uncomment it (TODO)
    # 개발자 메모: "아래 검사 코드를 나중에 살릴 것"
    # → 아래 4줄은 '#'로 주석 처리돼서 지금은 실행되지 않는다!

    #session_id = request.cookies.get('sessionid', None)   # (원래) 쿠키에서 세션ID 꺼내기
    #username = session_storage[session_id]                # (원래) 누구인지 확인
    #if username != 'admin':                               # (원래) admin이 아니면
    #    return render_template('index.html')              # (원래) 쫓아내기

    # ★ 검사 없이 바로 이 줄이 실행된다
    # session_storage 전체를 그대로 화면에 돌려준다 → 이 안에 뭐가 들어 있었는지 떠올려 보자
    return session_storage


if __name__ == '__main__':
    import os
    # create admin sessionid and save it to our storage
    # and also you cannot reveal admin's sesseionid by brute forcing!!! haha
    # 서버가 켜질 때 admin용 세션ID를 하나 미리 만들어 저장소에 넣어 둔다
    # (랜덤 64글자라 하나하나 대입해서 맞히는 건 불가능)
    session_storage[os.urandom(32).hex()] = 'admin'
    print(session_storage)
    app.run(host='0.0.0.0', port=8000)  # 8000번 포트로 서버 실행