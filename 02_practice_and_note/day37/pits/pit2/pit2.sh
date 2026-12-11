#!/bin/bash
set -euo pipefail

docker rm -f pit2-local pit2-all >/dev/null 2>&1 || true

# 只绑回环 —— 坑二
docker run -d --name pit2-local -p 18080:8000 python:3.12-slim \
  python -m http.server 8000 --bind 127.0.0.1

# 绑全网 —— 正确
docker run -d --name pit2-all -p 18081:8000 python:3.12-slim \
  python -m http.server 8000

sleep 2
docker ps --filter name=pit2 --format 'table {{.Names}}\t{{.Ports}}'

echo
echo "===== A. 宿主 curl 18080 复现坑二，预期失败 ====="
set +e
curl -m 3 -sS -o /dev/null -w "http_code=%{http_code}\n" http://127.0.0.1:18080
echo "curl exit=$?"
set -e

echo
echo "===== B. 宿主 curl 18081 预期 200 ====="
curl -m 3 -sS -o /dev/null -w "http_code=%{http_code}\n" http://127.0.0.1:18081

echo 
echo "===== C. 容器内部访问自己的 127.0.0.1:8000，预期 200， 服务没挂 ====="
docker exec pit2-local python -c \
  "import urllib.request; print('inside status:',
  urllib.request.urlopen('http://127.0.0.1:8000').status)"
