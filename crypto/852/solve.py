hex_list = [(hex(i)[2:].zfill(2).upper()) for i in range(256)]

with open('encfile', 'r') as f:
    plain_s = f.read()  

dec_list = []

for i in range(0, len(plain_s), 2):
    index = hex_list.index(plain_s[i:i+2]) 
    index = (index + 128) % 256            
    dec_list.append(hex_list[index])   # ✓ 정답 👍

dec_list = ''.join(dec_list)  
print(dec_list) 

bytes_dec_list = bytes.fromhex(dec_list)

with open('decfile.png', 'wb') as f:   # ▶ 그 16진수 글자들을 텍스트 파일 encfile에 저장
    f.write(bytes_dec_list)

# 복호화 과정 
# 1. encfile에 저장된걸 읽기
# 2. 2글자씩 끊기 (16진수)
# 3. hex_list에서 몇번째인지 찾고
# 4. -128 or +128 (mod 256) 
# 5. hex[???] 더한 값번째에 들어 있는 값
# 6. 바이트로 변경
# 7. answer.png로 저장