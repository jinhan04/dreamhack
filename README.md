# 🛡️ Dreamhack 풀이 저장소

사지방 PC에서는 브라우저만 쓰고, 실제 작업은 **GitHub Codespaces**(클라우드 리눅스)에서 한다.

```
사지방 브라우저 ──(443, 허용)──▶ Codespace ──(9043 등)──▶ 드림핵 서버
```

---

## 📦 세팅 현황

| 항목 | 위치 | 유지 여부 |
|---|---|---|
| 이 저장소 | GitHub | ✅ 영구 |
| `.devcontainer/` (도구 자동 설치) | 저장소 | ✅ 영구 |
| `proxy.sh`, 문제 폴더, 풀이 | 저장소 | ✅ **push한 것만** |
| pwntools, gdb, pwndbg, socat 등 | Codespace | ✅ Stop 후에도 유지 |
| socat 중계 실행 상태 | Codespace | ❌ 매번 다시 실행 |
| 드림핵 VM 주소/포트 | 드림핵 | ❌ VM마다 바뀜 |

- Codespace는 직접 삭제하거나 오래(기본 30일) 안 쓰면 삭제된다.
- 삭제돼도 새로 만들면 `.devcontainer/setup.sh`가 도구를 자동으로 다시 설치한다.
- **push만 해 두면 잃어버리는 건 없다.**

### 설치된 도구
| 도구 | 용도 |
|---|---|
| `gdb` + `pwndbg` | 디버깅 (포너블, 리버싱) |
| `nc` | 서버 직접 접속 |
| `pwntools` | 익스플로잇 작성 |
| `pycryptodome` | 크립토 |
| `requests` | 웹 요청 자동화 |
| `ROPgadget` | ROP 가젯 찾기 |
| `patchelf` | 문제 libc로 실행 |
| `socat` | 웹 문제 포트 중계 |

---

## 🚀 문제 푸는 순서

### 🟢 1. 시작
1. github.com/codespaces → 기존 Codespace 클릭해서 켜기
2. 저장소 맨 위로 이동
   ```bash
   cd /workspaces/dreamhack
   ```

### 📁 2. 문제 파일 준비
3. 폴더 만들기 (분야: `web` / `pwn` / `rev` / `crypto`)
   ```bash
   mkdir -p web/문제번호 && cd web/문제번호
   ```
4. 드림핵 `문제 파일 받기` → 탐색기에서 그 폴더 위로 끌어다 놓기 (안 보이면 ⟳ 새로고침)
5. 압축 풀기
   ```bash
   mv *.zip chall.zip && unzip chall.zip && ls -al
   ```

### 🔍 3. 분석
6. 코드 읽기
   - 웹: `app.py`에서 `@app.route`, `flag`, `request.cookies / args / form` 찾기
   - 포너블: `file chall`, `pwn checksec chall`, `gdb ./chall`

### 🌐 4. 서버 접속
7. 드림핵 `서버 생성하기` → Host, Port 확인
8. **새 터미널**(`+` 버튼)에서 접속
   - **웹 문제** (사지방에서 포트가 막혀 있어서 중계 필요)
     ```bash
     /workspaces/dreamhack/proxy.sh host3.dreamhack.games 포트번호
     ```
     → 터미널 패널의 `포트` 탭 → `8080` → 🌐 눌러서 열기
   - **포너블/시스템 문제** (중계 불필요)
     ```bash
     nc host3.dreamhack.games 포트번호
     ```

### ✍️ 5. 풀기 & 기록
9. 풀이 코드는 `solve.py`, 메모는 문제 폴더의 `README.md`
   - 어떤 취약점이었는지 / 어떻게 접근했는지 / 어디서 막혔는지

### 💾 6. 마무리 (중요)
10. 저장
    ```bash
    cd /workspaces/dreamhack
    git add . && git commit -m "문제번호 풀이" && git push
    ```
11. 중계 터미널 `Ctrl + C` → github.com/codespaces에서 **Stop codespace**

---

## 🧰 자주 쓰는 명령

### pwntools 템플릿 (`solve.py`)
```python
from pwn import *

context.log_level = 'debug'
LOCAL = False

if LOCAL:
    p = process('./chall')
else:
    p = remote('host3.dreamhack.games', 12345)

p.recvuntil(b'Input: ')
p.sendline(b'A' * 0x30)

p.interactive()
```

### 웹 요청 템플릿
```python
import requests

url = 'http://host3.dreamhack.games:12345/'
r = requests.get(url, cookies={'session': 'test'})
print(r.status_code)
print(r.text)
```

### gdb (pwndbg)
| 명령 | 뜻 |
|---|---|
| `disass main` | main 어셈블리 보기 |
| `b *main+30` | 멈춤점 |
| `r` | 실행 |
| `ni` / `si` | 한 줄 실행 (건너뛰기 / 들어가기) |
| `x/20gx $rsp` | 스택 보기 |
| `c` | 계속 |

### 웹 도구
- 리버싱 디컴파일: dogbolt.org
- 인코딩 변환: CyberChef
- SageMath: sagecell.sagemath.org

---

## 🧯 문제 해결

| 증상 | 해결 |
|---|---|
| 웹 문제 주소가 사지방에서 안 열림 | `proxy.sh`로 중계 |
| `curl`로도 안 열림 | VM 부팅 중일 수 있음. 1~2분 뒤 재시도 |
| `./chall` → `Permission denied` | `chmod +x chall` |
| `remote()` 연결 실패 | VM 꺼짐. 다시 생성하고 포트 수정 |
| `mv *.zip` 실패 | zip 업로드가 안 된 것. 다시 끌어다 놓기 |
| 탐색기에 폴더가 안 보임 | 탐색기 ⟳ 새로고침 |

---

## 📚 풀이 기록

| 번호 | 분야 | 상태 | 핵심 |
|---|---|---|---|
| 1151 | web | 진행 중 | 명령어 실행 기능 + 필터링 우회 문제 |
| 2325 | web | ✅ 완료 (2026-12-06) | 헤더 조작(`X-User: admin`, `Referer: /share`) / dict 넣은 순서 때문에 `/api/docs` 첫 번째에 플래그 문서 번호 노출 / 실수: `/api/doc` 오타 → JSONDecodeError |
| 931 | web | ✅ 완료 (2026-12-07) | 앞부분만 맞아도 `Good`을 알려주는 응답을 이용해 locker_num 4글자를 한 글자씩 전사 공격(최대 144번) → password 100~200 전사 공격 / 주의: `range` 끝 미포함, 플래그 끝 줄바꿈 때문에 정규식에 `re.S` 필요 |
