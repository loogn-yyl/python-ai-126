#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

printf 'print("v1")\n' > app.py

cat > Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
CMD ["python", "app.py"]
EOF

docker build -t d037/pit4-app:1 .

echo 
echo "===== A. 跑 v1，预期 v1 ====="
docker run --rm d037/pit4-app:1

printf 'print("v2")\n' > app.py

echo 
echo "===== B. 改了代码但没 build，还跑就标签，预期仍 v1 → 坑四 ====="
docker run --rm d037/pit4-app:1

echo
echo "===== C. build 新标签 v2 ====="
docker build -t d037/pit4-app:2 .
docker run --rm d037/pit4-app:2
docker run --rm d037/pit4-app:1

echo
echo "===== D. 镜像清单 ====="
docker images d037/pit4-app --format 'table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}'
