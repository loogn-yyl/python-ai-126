#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

docker rm -f pit5-exec pit5-shell >/dev/null 2>&1 || true

cat > app.py <<'EOF'
import signal, sys, time

def bye(*_):
    print("got SIGTERM, exit gracefully", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, bye)
print("running", flush=True)
while True:
    time.sleep(1)
EOF

cat > exec.Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
CMD ["python", "app.py"]
EOF

cat > shell.Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
CMD python app.py
EOF

docker build -f exec.Dockerfile   -t d037/pit5-exec  .
docker build -f shell.Dockerfile  -t d037/pit5-shell .

echo
echo "===== A. 两种 CMD 的配置 ====="
docker inspect d037/pit5-exec   --format 'exec : Cmd={{.Config.Cmd}}'
docker inspect d037/pit5-shell  --format 'shell: Cmd={{.Config.Cmd}}'

docker run -d --name pit5-exec  d037/pit5-exec
docker run -d --name pit5-shell d037/pit5-shell
sleep 1

echo 
echo "===== A2. 容器里 PID 1 到底是谁 ====="
docker exec pit5-exec   cat /proc/1/comm
docker exec pit5-shell  cat /proc/1/comm

echo 
echo "===== B. exec 形式 stop，预期秒级，退出码 0，日志有 got SIGTERM ====="
time docker stop pit5-exec
docker logs pit5-exec | tail -2

echo 
echo "===== C. shell 形式 stop，预期约 10 秒，退出码 137，日志无 got SIGTERM ====="
time docker stop pit5-shell
docker logs pit5-shell | tail -2

echo
echo "===== D. 退出码对照 ====="
docker ps -a --filter name=pit5 --format 'table {{.Names}}\t{{.Status}}'
