# Padding Oracle

## 🎯 목표
`/secure/secret`에 **admin_password**(8글자)를 넣으면 `flag.txt` 출력

## 🗺️ 풀이 계획
1. `/gb/`에서 admin 글(`The password is: ...`)의 **암호문** 구하기
2. `/secure/decrypt`를 **패딩 오라클**로 써서 암호문 복호화
3. 나온 비밀번호를 `/secure/secret?password=...`에 넣기 🚩

---

## 📂 app.py

### `/` , `/index`
- `{"status": "success", "result": null}` 만 나옴 (기능 없음)

### `/login` (GET)
| 파라미터 | 뜻 |
|---|---|
| `id` | 아이디 |
| `pw` | 비밀번호 |

1. `id`가 `accounts`에 있고 `pw`가 맞으면
2. `{"user_id": id, "group": "user"}` → JSON 글자 → latin-1 인코딩 → **AES 암호화**
3. base64 인코딩해서 **token**으로 돌려줌
- 실패하면 `Login failed.`
- ⚠️ `group`은 항상 **"user"** 로 고정

### `/gb/`
- 방명록 **전체 목록** 출력

### `/gb/<idx>`
- `idx`번 방명록 글 출력 (없으면 `article does not exists.`)

### `/secure/decrypt` (GET) 🔮 오라클
| 파라미터 | 뜻 |
|---|---|
| `e_data` | 암호화된 **글** (내가 마음대로 넣을 수 있음) |
| `token` | 로그인 때 받은 **토큰** |
| `sig` | 서명 |

1. 셋 중 하나라도 없으면 `error`
2. `e_data` 복호화 → `author`, `content` 꺼냄 ← **token 검사보다 먼저!**
3. `token` 복호화 → `user_id`, `group` 꺼냄
4. 아래 중 **하나라도** 맞으면 `content` 출력
   - `user_id == author` **그리고** `isValidSig(user_id, sig)` 통과
   - **또는** `group == "admin"`
- 오류 메시지가 **종류별로 다름** → 패딩 신호
  | 응답 | 뜻 (추측) |
  |---|---|
  | `ValueError` | 패딩 **틀림** ❌ |
  | `JSONDecodeError` | 패딩 **맞음** ✅ (내용은 엉망) |

### `/secure/secret` (GET)
- `password`가 `admin_password`와 같으면(`==`) `flag.txt` 앞 44글자 출력
- 파이썬 `==`는 느슨한 비교 아님 + `request.args`는 항상 글자 → 비교 우회 불가

### `main`
- `admin_password` = `password.txt` 앞 **8글자**
- 방명록에 글 2개 저장
  - admin: 제목 `Admin Password`, 내용 `The password is: {admin_password}` ⭐
  - guest: 제목 `Hello`, 내용 `World`

---

## 📂 Util

### Setup.py
- `os.urandom`으로 생성
  - `rand_key` 16바이트 (AES 키)
  - `admin_pw` 32바이트 (admin 로그인 비번)
  - `salt` 32바이트

### GuestBook.py
- `accounts`
  - `"guest": "guest"` ← 로그인 가능!
  - `"admin"`: `admin_pw` 파일 32바이트 (랜덤이라 못 맞힘)
- `isValidSig(author, sig)`: sha1 사용, latin-1 인코딩

### AESCrypto.py
- AES **CBC** 모드
- `BLOCK_SIZE = 16`, 키 16바이트

---

## 🔐 패딩 오라클 개념
- **CBC 복호화:** `평문n = AES복호화(암호문n) XOR 암호문n-1`
  - `AES복호화(암호문n)` = **중간값** (키 없으면 모름)
- **패딩(PKCS#7):** 남은 칸 수로 채움 (`01` / `02 02` / `03 03 03` ...)
- **공격 순서**
  1. `[가짜 앞 블록][진짜 암호문n]` 32바이트만 잘라서 `e_data`로 보냄
  2. 가짜 블록 마지막 바이트를 `00`~`FF` 대입 → "패딩 맞음"이면 끝이 `01`
  3. `중간값 = 넣은 값 XOR 01`
  4. `02 02`, `03 03 03` ... 으로 늘려 중간값 16바이트 전부 구함
  5. `평문n = 중간값 XOR 진짜 암호문n-1` (첫 블록은 IV와 XOR)
  6. 모든 블록 반복
- ⚠️ "패딩 맞음"이 우연히(`02 02`) 뜰 수 있음 → 끝에서 두 번째 바이트 바꿔서 재확인
- 키는 끝까지 모름. 알아내는 건 **중간값 → 평문**

---

## ❓ 확인할 것
- [ ] AESCrypto `decrypt`: IV를 어디서 가져오나? (`data[:16]`?) `unpad` 쓰나?
- [ ] 패딩 틀릴 때 진짜 `ValueError`가 오는지 직접 보내서 확인
- [ ] `/gb/`, `/gb/<idx>`에서 admin 글 **암호문** 모양
- [ ] GuestBook `saveGuestBook`: `{"author", "content"}` JSON을 통째로 암호화?
- [ ] 요청 수천 번 → **Codespaces 파이썬**으로 실행



---
{"result":{"articles":[{"author":"admin","idx":1,"title":"Admin Password"},{"author":"guest","idx":2,"title":"Hello"}]},"status":"success"}

{"result":{"article":{"author":"admin","enc_data":"eqlIDMc5WzAKzrfa9C6gc0jUjVfPRSrpKQQzieMbwsFIhOxjfNkzn2pyN+QXScQU4TLvBIdC7y6vY1U9Uwtb7w==","idx":1,"sig":"b03a489b8785cce33e4a104fe9084aed1449d5e0","title":"Admin Password"}},"status":"success"}