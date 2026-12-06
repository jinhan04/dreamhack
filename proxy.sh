#!/bin/bash
# 사용법: ./proxy.sh host3.dreamhack.games 9043
echo "중계 시작: localhost:8080 -> $1:$2  (끄기: Ctrl+C)"
socat TCP-LISTEN:8080,fork,reuseaddr TCP:$1:$2
