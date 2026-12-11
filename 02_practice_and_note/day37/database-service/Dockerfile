FROM python:3.12-slim

# 不让 Python 往磁盘写 .pyc，也不缓冲输出，日志能立刻看到
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 先只复制依赖清单，再装依赖 —— 这一步是为了让缓存命中
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 装完依赖，再复制源码
COPY . .

EXPOSE 8000

ENTRYPOINT ["python", "main.py"]
