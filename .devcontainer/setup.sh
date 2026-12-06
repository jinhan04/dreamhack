#!/bin/bash
set -e

# 1. 리눅스 기본 도구
sudo apt-get update
sudo apt-get install -y gdb netcat-openbsd file binutils patchelf \
    ltrace strace unzip gcc-multilib socat

# 2. 파이썬 해킹 도구
pip install pwntools pycryptodome requests ROPgadget

# 3. pwndbg (gdb를 포너블용으로 보기 좋게 바꿔줌)
git clone https://github.com/pwndbg/pwndbg ~/pwndbg
cd ~/pwndbg && ./setup.sh
