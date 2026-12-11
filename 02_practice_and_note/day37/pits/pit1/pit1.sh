#!/bin/bash
set -euo pipefail

printf 'six==1.16.0\n' > requirements.txt
printf 'print("app v1")\n' > app.py

cat > bad.Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN python -c "import time; time.sleep(2)"
CMD ["python", "app.py"]
EOF

cat > good.Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN python -c "import time; time.sleep(2)"
COPY app.py .
CMD ["python", "app.py"]
EOF

docker build --progress=plain -f bad.Dockerfile   -t d037/pit1-bad:v1   . 2>&1 | tee /tmp/pit1-bad-v1.log  | grep -c CACHED
docker build --progress=plain -f good.Dockerfile  -t d037/pit1-good:v1  . 2>&1 | tee /tmp/pit1-good-v1.log | grep -c CACHED

printf 'print("app v2")\n' > app.py

time docker build --progress=plain -f bad.Dockerfile   -t d037/pit1-bad:v1   . 2>&1 | tee /tmp/pit1-bad-v1.log  | grep -c CACHED
time docker build --progress=plain -f good.Dockerfile  -t d037/pit1-good:v1  . 2>&1 | tee /tmp/pit1-good-v1.log | grep -c CACHED
