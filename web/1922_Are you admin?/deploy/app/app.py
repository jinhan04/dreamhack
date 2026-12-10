from flask import Flask, redirect, request, render_template   # 웹 서버 도구
from selenium import webdriver                                 # 크롬을 코드로 조종하는 도구 (봇)
from selenium.webdriver.chrome.service import Service
from time import sleep
from os import urandom, environ                                # 랜덤 바이트, 환경 변수
from urllib.parse import quote, urlparse, parse_qs             # URL 인코딩/분해 도구
from base64 import b64decode, b64encode

app = Flask(__name__)
app.secret_key = urandom(32)                                   # 세션용 랜덤 키

FLAG = environ.get("FLAG", "DH{fake_flag}")                    # 환경 변수 FLAG (없으면 가짜)
PASSWORD = environ.get("PASSWORD", "1234")                     # 환경 변수 PASSWORD (없으면 1234)


def access_page(name, detail):                                 # 👀 관리자 봇
    try:
        user_info = f'admin:{PASSWORD}'                        # 👀 "admin:진짜비번"
        encoded_user_info = b64encode(user_info.encode()).decode()   # Base64 인코딩
        service = Service(executable_path="/chromedriver-linux64/chromedriver")  # 크롬 드라이버 위치
        options = webdriver.ChromeOptions()
        for _ in [
            "headless",                  # 화면 없이 실행
            "window-size=1920x1080",     # 창 크기
            "disable-gpu",               # GPU 끔
            "no-sandbox",                # 도커 안에서 실행하려고 보안 샌드박스 끔
            "disable-dev-shm-usage",     # 메모리 부족 방지
        ]:
            options.add_argument(_)
        driver = webdriver.Chrome(service=service, options=options)  # 크롬 실행
        driver.implicitly_wait(3)                              # 요소 찾을 때 최대 3초 대기
        driver.set_page_load_timeout(3)                        # 페이지 로딩 최대 3초
        driver.execute_cdp_cmd(
            'Network.setExtraHTTPHeaders',
            {'headers': {'Authorization': f'Basic {encoded_user_info}'}}
        )                                                      # 👀👀 이 크롬이 보내는 모든 요청에 관리자 인증 헤더 추가

        driver.execute_cdp_cmd('Network.enable', {})           # 네트워크 설정 적용
        driver.get(f"http://127.0.0.1:8000/")                  # 메인 페이지 먼저 방문
        driver.get(f"http://127.0.0.1:8000/intro?name={quote(name)}&detail={quote(detail)}")
                                                               # 👀 내가 준 name, detail로 intro 방문 (quote = URL 인코딩)
        sleep(1)                                               # 👀 1초 머무름 → 페이지 스크립트 실행 시간
    except Exception as e:
        print(e, flush=True)                                   # 오류 출력
        driver.quit()
        return False                                           # 실패
    driver.quit()                                              # 크롬 종료
    return True                                                # 성공


@app.route("/", methods=["GET"])
def index():
    return redirect("/intro")                                  # 메인 → intro로 이동


@app.route("/intro", methods=["GET"])
def intro():
    name = request.args.get("name")                            # 주소의 ?name= 값
    detail = request.args.get("detail")                        # 주소의 &detail= 값
    return render_template("intro.html", name=name, detail=detail)
                                                               # 👀 HTML에 그대로 들어가는지 intro.html 확인


@app.route("/report", methods=["GET", "POST"])
def report():                                                  # 신고 페이지
    if request.method == "POST":                               # 폼을 제출했을 때
        path = request.form.get("path")                        # 입력한 경로
        if not path:
            return render_template("report.html", msg="fail")  # 비었으면 실패
        else:
            parsed_path = urlparse(path)                       # 경로를 부분별로 분해
            params = parse_qs(parsed_path.query)               # ? 뒤를 딕셔너리로
            name = params.get("name", [None])[0]               # name 값 (없으면 None)
            detail = params.get("detail", [None])[0]           # detail 값

            if access_page(name, detail):                      # 👀 봇 출동
                return render_template("report.html", message="Success")
            else:
                return render_template("report.html", message="fail")
    else:
        return render_template("report.html")                  # 그냥 열면 신고 폼 보여 줌


@app.route("/whoami", methods=["GET"])
def whoami():
    user_info = ""
    authorization = request.headers.get('Authorization')       # 인증 헤더 읽기

    if authorization:
        user_info = b64decode(authorization.split('Basic ')[1].encode()).decode()
                                                               # "Basic " 뒤를 Base64 디코딩 → "id:pw"
    else:
        user_info = "guest:guest"                              # 헤더 없으면 손님

    id = user_info.split(":")[0]                               # : 앞 = 아이디
    password = user_info.split(":")[1]                         # : 뒤 = 비밀번호
    if ((id == 'admin') and (password == '[**REDACTED**]')):  # 진짜 관리자 비번과 비교
        message = FLAG                                         # 👀 관리자면 FLAG
        return render_template('whoami.html', id=id, message=message)
    else:
        message = "You are guest"
        return render_template('whoami.html', id=id, message=essage)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)                         # 8000번 포트로 서버 실행