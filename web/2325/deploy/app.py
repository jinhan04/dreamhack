# ============================================================
# 1. 라이브러리 불러오기
# ============================================================
from flask import Flask, render_template, request, jsonify, abort
# Flask          : 파이썬으로 웹 서버를 만드는 프레임워크
# render_template: templates/ 폴더의 HTML 파일을 화면으로 만들어 줌
# request        : 사용자가 보낸 요청(주소, 헤더, 쿠키 등)을 읽을 때 씀
# jsonify        : 파이썬 데이터를 JSON 형태로 응답해 줌 (API용)
# abort          : 에러 페이지(404 등)를 바로 돌려보냄

import os       # 운영체제 기능 (여기서는 랜덤 바이트 생성용)
import random   # 랜덤 숫자 생성


# ============================================================
# 2. 서버 기본 설정
# ============================================================
app = Flask(__name__)            # 웹 서버 객체 생성
app.secret_key = os.urandom(32)  # 세션 암호화 키 (32바이트 랜덤)
                                 # → 이 문제에서는 세션을 안 쓰니까 신경 안 써도 됨

FLAG = open('flag.txt', 'r').read().strip()
# flag.txt를 읽어서 FLAG 변수에 저장
# .strip()은 앞뒤 공백/줄바꿈 제거
# ※ 내가 받은 flag.txt는 가짜, 드림핵 서버에 진짜가 있음


# ============================================================
# 3. 플래그 문서 번호 정하기
# ============================================================
flag_doc_id = random.randint(100, 999)
# 100 ~ 999 중 랜덤한 숫자 하나 = 플래그가 숨겨진 문서 번호
# 서버가 켜질 때마다 바뀜 → 번호를 미리 알 수 없음


# ============================================================
# 4. 문서 저장소 만들기 (데이터베이스 대신 파이썬 dict 사용)
# ============================================================
documents = {
    # ⚠️ 플래그 문서를 dict에 "가장 먼저" 넣음
    #    파이썬 dict는 넣은 순서를 기억함 → 나중에 반복문 돌리면 이게 첫 번째로 나옴
    flag_doc_id: {
        'title': 'Confidential Report - Access Restricted',   # 제목
        'content': f'This is a confidential internal document.\n\n'
                   f'Document ID: {flag_doc_id}\n'
                   f'Classification: TOP SECRET\n\n'
                   f'<!-- FLAG: {FLAG} -->\n\n'   # ⚠️ 플래그가 HTML 주석 안에 있음
                                                   #    → 화면에 안 보일 수 있음, 소스 보기 필요
                   f'This document contains sensitive information and should only be accessed by authorized personnel.',
        'classification': 'confidential',   # 등급: 기밀 (관리자만 볼 수 있음)
        'author': 'System Administrator'    # 작성자
    }
}

# 나머지 문서 0 ~ 999번 채우기
for i in range(1000):                 # i = 0, 1, 2, ..., 999
    if i not in documents:            # 플래그 문서 번호는 이미 있으니 건너뜀
        uid = random.randint(0, 9)    # 작성자 번호 랜덤 (User0 ~ User9)
        documents[i] = {
            'title': f'Document #{i:03d}',   # 예: Document #007 (3자리로 맞춤)
            'content': f'This is document number {i}.\n\n'
                       f'Content: Lorem ipsum dolor sit amet, ...\n\n'   # 의미 없는 더미 문장
                       f'Document ID: {i}\n'
                       f'Created: 2025-01-{(i % 28) + 1:02d}\n'          # 날짜 1~28일 중 하나
                       f'Author: User{uid}',
            'classification': 'public' if random.randint(0, 2) == 0 else 'internal',
            # 0, 1, 2 중 0이 나오면 public(공개), 아니면 internal(내부용)
            # → 약 1/3은 공개, 2/3는 내부용
            'author': f'User{uid}'
        }

# 결과: 문서 1000개
#   - 기밀(confidential) 1개 ← 플래그
#   - 공개(public) 약 333개
#   - 내부(internal) 약 666개


# ============================================================
# 5. 페이지(주소)별 동작
# ============================================================

# --- 메인 페이지 ---
@app.route('/')                  # 주소: http://서버/
def index():
    return render_template('index.html')   # index.html 보여주기


# --- 공유 페이지 ---
@app.route('/share')             # 주소: http://서버/share
def share():
    return render_template('share.html')   # share.html 보여주기
    # 원래 의도: 사용자는 이 페이지의 링크를 눌러서 문서로 이동해야 함


# --- 문서 보기 페이지 (핵심) ---
@app.route('/doc/<int:doc_id>')  # 주소: http://서버/doc/123
                                 # <int:doc_id> → 주소의 숫자 부분을 doc_id 변수로 받음
def view_document(doc_id):

    referer = request.headers.get('Referer', '')
    # ⚠️ Referer 헤더 = "어느 페이지에서 왔는지"를 브라우저가 알려주는 값
    #    없으면 빈 문자열 ''
    #    하지만 요청 보내는 사람이 아무 값이나 넣을 수 있음

    user_level = request.headers.get('X-User', 'guest')
    # ⚠️ X-User 헤더 = 사용자 등급 (개발자가 임의로 만든 헤더)
    #    없으면 'guest'
    #    역시 요청 보내는 사람이 마음대로 'admin'이라고 적을 수 있음 ← 핵심 취약점

    # 번호 범위 검사: 0 ~ 999만 허용
    if doc_id < 0 or doc_id >= 1000:
        abort(404)               # 범위 밖이면 404 Not Found

    # 존재하는 문서인지 검사
    if doc_id not in documents:
        abort(404)

    document = documents[doc_id]  # 해당 번호 문서 꺼내기

    # [검사 1] share 페이지를 거쳐서 왔는지
    if '/share' not in referer:
        # Referer 안에 '/share'라는 글자만 들어 있으면 통과
        # ⚠️ 그냥 Referer: /share 라고 적어 보내면 통과됨
        return render_template('error.html',
            message="Access denied. Documents can only be accessed from the share page."), 403
            # 403 Forbidden = 접근 거부

    # [검사 2] 문서 등급에 따른 권한 확인
    if document['classification'] == 'confidential':   # 기밀 문서라면
        if user_level != 'admin':                       # admin이 아니면 거부
            # ⚠️ X-User: admin 이라고 적어 보내면 통과됨
            return render_template('error.html',
                message="Insufficient privileges. Administrator access required."), 403

    elif document['classification'] == 'internal':     # 내부 문서라면
        if user_level == 'guest':                       # guest만 아니면 통과
            return render_template('error.html',
                message="Internal documents require user authentication."), 401
                # 401 Unauthorized = 인증 필요

    # 모든 검사 통과 → 문서 내용 보여주기
    return render_template('document.html', doc=document, doc_id=doc_id)


# --- 문서 목록 API ---
@app.route('/api/docs')          # 주소: http://서버/api/docs
def list_docs():
    SHOW_COUNT = 15              # 최대 15개까지만 보여줌

    user_level = request.headers.get('X-User', 'guest')
    # ⚠️ 여기서도 X-User 헤더를 그대로 믿음

    visible_docs = []            # 보여줄 문서 목록을 담을 빈 리스트

    for doc_id, doc in documents.items():
        # ⚠️ documents를 "넣은 순서대로" 돌기 때문에
        #    플래그 문서가 가장 먼저 검사됨

        if doc['classification'] == 'public':
            # 공개 문서 → 누구나 볼 수 있음
            visible_docs.append({'id': doc_id, 'title': doc['title'], 'classification': doc['classification']})

        elif doc['classification'] == 'internal' and user_level != 'guest':
            # 내부 문서 → guest가 아니면 볼 수 있음
            visible_docs.append({'id': doc_id, 'title': doc['title'], 'classification':