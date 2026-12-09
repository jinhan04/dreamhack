#!/usr/bin/env python3

hex_list = [(hex(i)[2:].zfill(2).upper()) for i in range(256)]
# ▶ 0~255를 두 글자 16진수 대문자로 만든 목록: ['00', '01', ..., '0A', ..., 'FF']
#   hex(10) = '0xa' → [2:]로 '0x' 떼기 → 'a' → zfill(2)로 '0a' → upper()로 '0A'

with open('flag.png', 'rb') as f:   # ▶ 플래그가 그려진 PNG 그림을 'rb'(바이너리)로 열기
    plain_s = f.read()               # ▶ 파일 전체를 바이트 덩어리로 읽음 (바이트 하나 = 0~255 숫자)

plain_list = [hex(i)[2:].zfill(2).upper() for i in plain_s]
# ▶ 그림의 바이트 하나하나를 두 글자 16진수로 바꾼 목록. 예: ['89', '50', '4E', '47', ...]

enc_list = list(range(len(plain_list)))   # ▶ 결과를 담을 빈자리 (길이만 맞춰 둔 것, 값은 곧 덮어씀)

for i in range(len(plain_list)):          # ▶ 바이트 하나씩 반복
    hex_b = plain_list[i]                 # ▶ 지금 바이트 (예: '89')
    index = hex_list.index(hex_b)         # ▶ hex_list에서 몇 번째인지 → 사실 그 바이트의 숫자값 그대로 (0x89 = 137)
    enc_list[i] = hex_list[(index + 128) % len(hex_list)]
    # ▶ ⭐ 핵심: 숫자에 128을 더하고, 256을 넘으면 % 256으로 다시 0부터 (시계처럼 한 바퀴 돌기)
    #   예: 137 + 128 = 265 → 265 % 256 = 9 → '09'

enc_list = ''.join(enc_list)   # ▶ 목록을 한 줄 글자로 붙임: '0950...'

with open('encfile', 'w', encoding='utf-8') as f:   # ▶ 그 16진수 글자들을 텍스트 파일 encfile에 저장
    f.write(enc_list)

# 암호화 과정
# 1. flag.png를 바이트로 읽기 
# 2. 바이트를 헥스로 변경 후 뒷 두자리만 뽑기(0x 날리기) 9a
# 3. 두자리로 변경 (zfill) 
# 4. hex_list에서 몇번째에 있는지 13
# 5. + 128 (mod 256) 13 +128
# 6. 한줄로 붙힘(join) hex(list[111])
# 7. encfile에 저장
