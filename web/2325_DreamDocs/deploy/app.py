from flask import Flask, render_template, request, jsonify, abort
import os
import random


app = Flask(__name__)
app.secret_key = os.urandom(32)  # 세션 암호화용 키 (이 문제에서는 세션을 쓰지 않음)

FLAG = open('flag.txt', 'r').read().strip()  # 서버에 있는 flag 읽기

flag_doc_id = random.randint(100, 999)  # 기밀 문서 번호: 서버가 켜질 때 100~999 중 하나로 정해짐

documents = { # 기밀 문서 document에 가장 먼저 들어감
    flag_doc_id: {
        'title': 'Confidential Report - Access Restricted',
        # 본문 안 HTML 주석(<!-- -->)에 FLAG가 숨어 있음 → 화면엔 안 보이고 페이지 소스에서 보임
        'content': f'This is a confidential internal document.\n\nDocument ID: {flag_doc_id}\nClassification: TOP SECRET\n\n<!-- FLAG: {FLAG} -->\n\nThis document contains sensitive information and should only be accessed by authorized personnel.',
        'classification': 'confidential',  # 등급: 기밀
        'author': 'System Administrator'
    }
}

# 0~999번 문서를 채움 (기밀 문서 번호는 이미 있으니 건너뜀)
for i in range(1000):
    if i not in documents:
        uid = random.randint(0, 9)  # 작성자 번호 랜덤
        documents[i] = {
            'title': f'Document #{i:03d}',  # 예: Document #007
            'content': f'This is document number {i}.\n\nContent: Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.\n\nDocument ID: {i}\nCreated: 2025-01-{(i % 28) + 1:02d}\nAuthor: User{uid}',
            # 1/3 확률로 public(공개), 2/3 확률로 internal(내부용)
            'classification': 'public' if random.randint(0, 2) == 0 else 'internal',
            'author': f'User{uid}'
        }

@app.route('/')
def index():
    return render_template('index.html')  # 메인 페이지

@app.route('/share')
def share():
    return render_template('share.html')  # 문서 공유 페이지

@app.route('/doc/<int:doc_id>')  # 주소의 숫자가 doc_id로 들어옴 (예: /doc/123)
def view_document(doc_id):
    referer = request.headers.get('Referer', '')         # 요청 헤더 Referer: "어느 페이지에서 왔는지"
    user_level = request.headers.get('X-User', 'guest')  # 요청 헤더 X-User: 사용자 등급, 없으면 guest

    if doc_id < 0 or doc_id >= 1000:  # 0~999 범위 밖이면 404
        abort(404)
    
    if doc_id not in documents:  # 없는 문서면 404
        abort(404)
    
    document = documents[doc_id]  # 요청한 문서 꺼내기

    if '/share' not in referer: # referer에 /share 있어야 함
        return render_template('error.html', 
            message="Access denied. Documents can only be accessed from the share page."), 403
    
    if document['classification'] == 'confidential': # confidential
        if user_level != 'admin': # admin
            return render_template('error.html', 
                message="Insufficient privileges. Administrator access required."), 403
    
    elif document['classification'] == 'internal':  # 내부 문서는
        if user_level == 'guest':                     # guest만 아니면 통과
            return render_template('error.html', 
                message="Internal documents require user authentication."), 401
    
    # 검사를 모두 통과하면 문서 내용을 보여줌
    return render_template('document.html', doc=document, doc_id=doc_id)

@app.route('/api/docs')  # 볼 수 있는 문서 목록을 JSON으로 돌려줌
def list_docs():
    SHOW_COUNT = 15  # 최대 15개까지만 보여줌
    user_level = request.headers.get('X-User', 'guest') # get
    visible_docs = []
    
    # documents를 넣은 순서대로 확인 (기밀 문서가 맨 처음)
    for doc_id, doc in documents.items():
        if doc['classification'] == 'public':  # 공개 문서는 누구나
            visible_docs.append({'id': doc_id, 'title': doc['title'], 'classification': doc['classification']})
        elif doc['classification'] == 'internal' and user_level != 'guest':  # 내부 문서는 guest가 아니면
            visible_docs.append({'id': doc_id, 'title': doc['title'], 'classification': doc['classification']})
        elif doc['classification'] == 'confidential' and user_level == 'admin':  # 기밀 문서는 admin만
            visible_docs.append({'id': doc_id, 'title': doc['title'], 'classification': doc['classification']})
        if len(visible_docs) >= SHOW_COUNT:  # 15개 차면 멈춤
            break
    
    return jsonify(visible_docs)  # 문서 번호·제목·등급만 돌려줌 (본문은 없음)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)