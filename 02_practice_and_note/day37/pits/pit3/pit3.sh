#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

printf 'DB_PASS=book1234\n' > .env
printf 'print("app")\n' > app.py

cat > Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY . .
CMD ["python", "app.py"]
EOF

docker build -t d037/pit3-leak:v1 .

echo 
echo "===== A. v1 镜像里能直接打出 .env，泄露证据 ====="
docker run --rm d037/pit3-leak:v1 cat /app/.env

echo 
echo "===== B. 补 .dockerignore 后重建 v2 ====="
printf '.env\n' > .dockerignore
docker build -t d037/pit3-leak:v2 .
docker run --rm d037/pit3-leak:v2 ls -a /app

echo 
echo "===== C. v2 再 cat .env，预期失败 ====="
set +e
docker run --rm d037/pit3-leak:v2 cat /app/.env
echo "cat exit=$?"
set -e
