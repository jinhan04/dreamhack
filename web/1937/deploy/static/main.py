import random
from js import document, DOMParser, URL, FileReader, console, setTimeout, window
# ▶ pyscript(Pyodide) = 브라우저 안에서 파이썬을 돌리는 도구. js 모듈로 자바스크립트 기능(document 등)을 그대로 씀
from pyodide.http import pyfetch                      # ▶ 브라우저의 fetch를 파이썬에서 쓰는 버전
from pyodide.ffi import create_proxy                  # ▶ 파이썬 함수를 자바스크립트 이벤트에 연결할 때 씀
from pyodide.ffi.wrappers import set_interval, clear_interval  # ▶ 일정 시간마다 반복 실행 / 멈춤

svg_mover = None   # ▶ 지금 움직이고 있는 SVG 관리 객체 (처음엔 없음)

class SvgMover:
    # ▶ SVG 안의 path(선)들을 랜덤하게 흔들리게 만드는 클래스. 공격과는 관계없는 "꾸미기" 부분
    def __init__(self, svg_element, interval=100):
        self.svg_element = svg_element
        self.container = document.getElementById('svg-container')  # ▶ 큰 화면 칸
        self.container.innerHTML = ""                               # ▶ 칸 비우기
        self.container.appendChild(self.svg_element)                # ▶ SVG "요소(객체)"를 칸에 붙임

        self.paths = self.svg_element.getElementsByTagName("path")  # ▶ SVG 안의 path 전부 찾기

        self.positions = [{'x': 0, 'y': 0} for _ in range(len(self.paths))]   # ▶ 각 path 위치
        self.directions = [{'x': random.choice([-1, 1]), 'y': random.choice([-1, 1])} for _ in range(len(self.paths))]  # ▶ 각 path 이동 방향

        self.interval = interval
        self.timer = set_interval(self.animate, self.interval)     # ▶ interval(ms)마다 animate 실행

    def animate(self):
        # ▶ path를 조금씩 움직이고, 범위(±40)를 넘으면 방향 반대로
        for i, path in enumerate(self.paths):
            pos = self.positions[i]
            dir = self.directions[i]

            pos['x'] += dir['x'] * random.uniform(0.1, 0.5)
            pos['y'] += dir['y'] * random.uniform(0.1, 0.5)

            if pos['x'] > 40 or pos['x'] < -40:
                dir['x'] *= -1
            if pos['y'] > 40 or pos['y'] < -40:
                dir['y'] *= -1

            path.setAttribute("transform", f"translate({pos['x']}, {pos['y']})")

    def stop(self):
        if hasattr(self, 'timer'):
            clear_interval(self.timer)   # ▶ 움직임 멈추기

def load_svg_from_string(svg_string):
    # ▶ 첫 번째 버전. 아래에 같은 이름 함수가 또 있어서 이건 덮어써지고 안 쓰임
    parser = DOMParser.new()
    doc = parser.parseFromString(svg_string, "image/svg+xml")
    return doc.documentElement

def handle_upload(event):
    # ▶ 업로드 폼 submit 때 브라우저에서 미리보기하는 함수. 봇 공격 흐름과는 관계없음
    event.preventDefault()
    file_input = document.getElementById('file-input')
    file = file_input.files.item(0)
    if file:
        file_reader = FileReader.new()
        file_reader.onload = create_proxy(lambda e: load_new_svg(file_reader.result))
        file_reader.readAsText(file)

def load_svg_from_string(svg_string):
    # ▶ 진짜 쓰이는 버전 = "필터(검사기)"
    parser = DOMParser.new()
    doc = parser.parseFromString(svg_string, "image/svg+xml")   # ▶ 글자를 SVG 구조(트리)로 해석

    if doc.documentElement.tagName != "svg" or doc.documentElement.namespaceURI not in ["http://www.w3.org/2000/svg", "x"]:
        raise ValueError("Root element is not [svg] or has incorrect namespace")
        # ▶ 검사 1: 맨 바깥 태그가 svg이고, xmlns가 맞는지

    allowed_elements = [
        "svg", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon",
        "text", "tspan", "textPath", "altGlyph", "altGlyphDef", "altGlyphItem",
        "glyphRef", "altGlyph", "animate", "animateColor", "animateMotion",
        "animateTransform", "mpath", "set", "desc", "title", "metadata",
        "defs", "g", "symbol", "use", "image", "switch", "style"
    ]
    # ▶ 허용된 "태그 이름" 목록 (화이트리스트). script는 여기 없음 → 그래서 아까 방법이 막힌 것

    elements = doc.getElementsByTagName("*")       # ▶ 모든 태그를 하나씩
    for element in elements:
        if element.tagName not in allowed_elements:
            raise ValueError(f"Disallowed SVG element found: {element.tagName}")
            # ▶ 검사 2: 목록에 없는 태그가 하나라도 있으면 거부
    # ▶ 생각해 볼 점: 이 함수는 "태그 이름"만 검사해요. 그 외에 검사하는 게 있나요?

    return doc.documentElement

def load_new_svg(svg_content):
    svg_container = document.getElementById('svg-container')
    original_svg_content = document.getElementById('original-svg-content')   # ▶ 오른쪽 작은 미리보기 칸

    try:
        svg_element = load_svg_from_string(svg_content)    # ▶ 위의 필터 통과하는지 검사
        if svg_element.tagName != "svg":
            original_svg_content.innerHTML = "Invalid SVG!!"
            svg_container.innerHTML = "Invalid SVG!!"
            raise ValueError("Not a valid SVG")
    except Exception as e:
        original_svg_content.innerHTML = "Invalid SVG!!"   # ▶ 필터에 걸리면 여기서 끝
        svg_container.innerHTML = "Invalid SVG!!"
        console.error(f"Invalid SVG: {e}")
        return

    original_svg_content.innerHTML = svg_content
    # ▶ 필터 통과 후, 업로드한 SVG "원본 글자"를 그대로 미리보기 칸에 넣음 (innerHTML)

    svg_element = load_svg_from_string(svg_content)
    svg_container.innerHTML = ""
    svg_container.appendChild(svg_element)          # ▶ 큰 칸에도 SVG 붙이기

    initialize_svg_mover(svg_content)               # ▶ 움직이기 시작

def initialize_svg_mover(svg_content):
    global svg_mover
    svg_element = load_svg_from_string(svg_content)
    if svg_mover:
        svg_mover.stop()                            # ▶ 이전 애니메이션 멈춤
    svg_mover = SvgMover(svg_element, interval=50)  # ▶ 새로 시작

async def fetch_svg(file):
    response = await pyfetch(file)                  # ▶ 서버에서 업로드된 SVG 파일 내용 가져오기
    svg_content = await response.text()             # ▶ 글자로 꺼내기
    load_new_svg(svg_content)                       # ▶ 검사 후 화면에 넣기

upload_form = document.getElementById('upload-form')
upload_form.addEventListener('submit', create_proxy(handle_upload))

async def main():
    # ▶ 페이지 열리면 가장 먼저 실행. 주소의 ?file= 값을 꺼냄 (봇이 방문하는 주소: ?file=uploads/내파일)
    file = window.location.search.split('file=')[1] if 'file=' in window.location.search else 'uploads/default.svg'
    await fetch_svg(file)

import asyncio
asyncio.ensure_future(main())   # ▶ main() 실행 시작