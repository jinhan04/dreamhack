# =====================================================================
# 📍 흐름 번호 읽는 법 (세 파일 공통)
#   [⓪]       서버가 켜질 때 딱 한 번 실행되는 준비 단계
#   [①]~[⑧]   SVG를 올린 뒤 봇이 페이지를 여는 공격 흐름 순서
#   [②-3]     = ②번 단계 안의 3번째 줄 (작은 번호 순서대로 따라가면 됨)
#   → 다음:   다른 파일로 넘어갈 때 어디로 가는지 표시
#   [흐름 밖]  봇 공격 흐름과 관계없는 코드
#
#   파일 위치: app.py(서버) / templates/index.html(페이지) / static/main.py(브라우저 안 파이썬)
#   시작점: index.html [①-1] (업로드 버튼 누르기)
# =====================================================================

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

# [⓪-1] 서버 준비 시작: Flask 앱을 만들고 업로드 폴더를 정함
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER # 업로드 폴더

os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # ▶ uploads 폴더가 없으면 만듦
# [⓪-2] ↑ uploads 폴더 준비

# [⓪-3] 플래그를 미리 읽어 FLAG 변수에 담아 둠 → 나중에 [③-1]에서 쿠키 값으로 쓰임
try:
    FLAG = open("./flag", "r").read()      # ▶ flag 파일에서 진짜 플래그를 읽음
except:
    FLAG = "[**FLAG**]"                    # ▶ 파일이 없으면(내 로컬 환경) 가짜 값

@app.route('/')
def index():
    # [④-1] 봇이 [③-5]에서 연 주소(/?file=uploads/랜덤ID_파일명)가 여기로 들어옴
    # ▶ ?file= 값(업로드한 파일 경로)을 index.html에 넘겨서 화면에 보여 줌
    file = request.args.get('file', 'uploads/default.svg')
    # [④-2] index.html을 돌려줌. 이때 페이지엔 아직 SVG가 없고 빈 상자만 있음
    #        (참고: index.html은 {{ file }}을 실제로 쓰지 않음. main.py가 주소창에서 직접 꺼냄 → [⑤-1])
    #        → 다음: index.html [④-3] (봇 크롬이 페이지를 읽기 시작)
    return render_template('index.html', file=file)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    # [⑤-3] main.py [⑤-2]의 fetch 요청이 여기로 옴
    # ▶ 업로드된 파일을 그대로 돌려줌 (SVG면 브라우저가 SVG로 해석)
    # [⑤-4] 내가 올린 SVG "글자 그대로"를 돌려줌 → 다음: main.py [⑤-5]
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/upload', methods=['POST'])
def upload_file():
    # [②-1] index.html [①-3]에서 보낸 업로드 요청이 여기로 들어옴
    if 'file' not in request.files:        # ▶ 파일이 안 왔으면 되돌려 보냄
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':                # ▶ 파일 이름이 비어 있어도 되돌려 보냄
        return redirect(request.url)
    # [②-2] ↑ 파일이 제대로 왔는지만 확인
    if file:
        filename = secure_filename(file.filename)   # ▶ 파일 "이름"의 ../ 같은 위험 글자만 정리. 내용은 검사 안 함!
        # [②-3] ↑ 이름만 정리. 파일 "내용"은 서버가 한 번도 안 봄
        unique_id = uuid.uuid4().hex                # ▶ 랜덤 ID를 붙여 이름 겹침 방지
        unique_filename = f"{unique_id}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        # [②-4] ↑ uploads/랜덤ID_파일명 으로 저장
        read_file(unique_filename)                  # ▶ 업로드하자마자 봇이 그 파일을 열어 봄 (신고 버튼이 따로 없음)
        # [②-5] ↑ 봇 출동! → 다음: 아래 read_file [③-1]
        #        (봇이 다 끝날 때까지 여기서 기다렸다가 [⑧-3]으로 내려옴)
        return redirect(url_for('index', file=f'uploads/{unique_filename}'))
        # [⑧-3] 봇이 끝난 뒤에야 내 브라우저에 응답을 돌려줌 → 다음: index.html [⑧-4]
    return '', 204

def read_file(filename):
    driver = None
    cookie = {"name": "flag", "value": FLAG}        # ▶ 쿠키 이름 flag, 값 = 진짜 FLAG
    cookie.update({"domain": "127.0.0.1"})          # ▶ 이 쿠키는 127.0.0.1 사이트에서만 쓰임
    # [③-1] ↑ 봇이 들고 갈 쿠키 준비 (값은 [⓪-3]에서 읽은 FLAG)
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
        # [③-2] ↑ 봇 크롬 설정 준비

        driver = webdriver.Chrome(service=service, options=options)  # ▶ 봇 크롬 실행
        driver.implicitly_wait(3)        # ▶ 요소 찾을 때 최대 3초 기다림
        driver.set_page_load_timeout(3)  # ▶ 페이지 로딩은 최대 3초
        # [③-3] ↑ 봇 크롬 켜기 + 시간 제한 걸기

        driver.get("http://127.0.0.1:8000/")        # ▶ 쿠키를 넣으려면 그 사이트에 먼저 들어가 있어야 해서 일단 방문
        driver.add_cookie(cookie) # 플래그가 있음
        # ▶ (보충) 봇 크롬에 flag 쿠키 장착 → 이 크롬의 127.0.0.1 페이지에서 document.cookie로 읽힘 #내가 만든 쿠키~
        # [③-4] ↑ 127.0.0.1에 한 번 들어가서 flag 쿠키 장착
        driver.get(f"http://127.0.0.1:8000/?file=uploads/{filename}")
        # ▶ 내가 올린 파일을 보여 주는 페이지 방문 → 파일 안에 스크립트가 있으면 봇 크롬에서 실행됨
        # [③-5] ↑ 내 SVG를 보여 주는 페이지 열기 → 다음: 위쪽 index() [④-1]
        #        ([④]~[⑦]이 봇 크롬 안에서 일어나는 동안, 파이썬은 바로 아래 [⑧-1] 줄에서 기다림)

        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "svg")))
        # ▶ 페이지에 svg 요소가 뜰 때까지 최대 10초 기다림 → 이 동안 내 스크립트가 일할 시간이 생김 #너도 상번 해라
        # [⑧-1] ↑ main.py [⑦-4]에서 svg가 화면에 붙으면 기다림 끝

    except Exception as e:
        driver.quit()       # ▶ 오류 나면 크롬 종료
        return False
    driver.quit()           # ▶ 끝나면 크롬 종료
    # [⑧-2] ↑ 봇 크롬 종료 = 쿠키도 같이 사라짐. 그 전에 내 코드가 할 일을 끝내야 함
    #        → 다음: 위쪽 upload_file [⑧-3]으로 돌아감
    return True

# [⓪-4] 서버를 8000번 포트로 켬. 이후 요청을 기다림 → 시작점: index.html [①-1]
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
