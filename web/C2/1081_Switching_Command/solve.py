"""
// index.php
username post
data->username

admin -> no hack
ELECT * FROM users WHERE username = ? AND password = ?

guest -> test.php

// test.php
auth에서 command 함수 사용
command에서 \n 삭제
guest이면 command 실행

// docker-compose.yml
environment:
      MYSQL_DATABASE: dreamhack
      MYSQL_USER: dreamhack
      MYSQL_PASSWORD: dreamhack
      MYSQL_ROOT_PASSWORD: S5tr0ng_Passw0rd1234!@#
    volumes:
      - ./deploy/mysql_init:/docker-entrypoint-initdb.d/




"""