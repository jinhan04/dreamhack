from flask import Flask, request, send_from_directory, redirect, url_for, render_template, current_app
from werkzeug.utils import secure_filename
import os
import threading
import time
import uuid
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
# ▶ selenium = 파이썬으로 크롬을 조종하는 도구 (봇을 만들 때 씀)

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER # 업로드 폴더

os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # ▶ uploads 폴더가 없으면 만듦

try:
    FLAG = open("./flag", "r").read()      # ▶ flag 파일에서 진짜 플래그를 읽음
except:
    FLAG = "[**FLAG**]"                    # ▶ 파일이 없으면(내 로컬 환경) 가짜 값

@app.route('/')
def index():
    # ▶ ?file= 값(업로드한 파일 경로)을 index.html에 넘겨서 화면에 보여 줌
    file = request.args.get('file', 'uploads/default.svg')
    return render_template('index.html', file=file)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    # ▶ 업로드된 파일을 그대로 돌려줌 (SVG면 브라우저가 SVG로 해석)
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:        # ▶ 파일이 안 왔으면 되돌려 보냄
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':                # ▶ 파일 이름이 비어 있어도 되돌려 보냄
        return redirect(request.url)
    if file:
        filename = secure_filename(file.filename)   # ▶ 파일 "이름"의 ../ 같은 위험 글자만 정리. 내용은 검사 안 함!
        unique_id = uuid.uuid4().hex                # ▶ 랜덤 ID를 붙여 이름 겹침 방지
        unique_filename = f"{unique_id}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        read_file(unique_filename)                  # ▶ 업로드하자마자 봇이 그 파일을 열어 봄 (신고 버튼이 따로 없음)
        return redirect(url_for('index', file=f'uploads/{unique_filename}'))
    return '', 204

def read_file(filename):
    driver = None
    cookie = {"name": "flag", "value": FLAG}        # ▶ 쿠키 이름 flag, 값 = 진짜 FLAG
    cookie.update({"domain": "127.0.0.1"})          # ▶ 이 쿠키는 127.0.0.1 사이트에서만 쓰임
    try:
        service = Service(executable_path="/usr/local/bin/chromedriver") # 실행가능한 경로
        # ▶ (보충) 파이썬이 크롬을 조종하게 해 주는 드라이버 프로그램 위치
        options = webdriver.ChromeOptions() # 봇
        # ▶ (보충) 정확히는 봇 크롬의 "설정 묶음"
        for arg in [
            "headless",                 # ▶ 화면 없이 실행
            "window-size=1920x1080",    # ▶ 가상 화면 크기
            "disable-gpu",              # ▶ 그래픽카드 안 씀
            "no-sandbox",               # ▶ 도커 안에서 크롬이 돌게 하는 옵션
            "disable-dev-shm-usage",    # ▶ 메모리 부족 오류 방지
        ]:
            options.add_argument(arg)

        driver = webdriver.Chrome(service=service, options=options)  # ▶ 봇 크롬 실행
        driver.implicitly_wait(3)        # ▶ 요소 찾을 때 최대 3초 기다림
        driver.set_page_load_timeout(3)  # ▶ 페이지 로딩은 최대 3초

        driver.get("http://127.0.0.1:8000/")        # ▶ 쿠키를 넣으려면 그 사이트에 먼저 들어가 있어야 해서 일단 방문
        driver.add_cookie(cookie) # 플래그가 있음
        # ▶ (보충) 봇 크롬에 flag 쿠키 장착 → 이 크롬의 127.0.0.1 페이지에서 document.cookie로 읽힘 #내가 만든 쿠키~
        driver.get(f"http://127.0.0.1:8000/?file=uploads/{filename}")
        # ▶ 내가 올린 파일을 보여 주는 페이지 방문 → 파일 안에 스크립트가 있으면 봇 크롬에서 실행됨

        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "svg")))
        # ▶ 페이지에 svg 요소가 뜰 때까지 최대 10초 기다림 → 이 동안 내 스크립트가 일할 시간이 생김 #너도 상번 해라 

    except Exception as e:
        driver.quit()       # ▶ 오류 나면 크롬 종료
        return False
    driver.quit()           # ▶ 끝나면 크롬 종료
    return True

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)