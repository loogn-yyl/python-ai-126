FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN python -c "import time; time.sleep(2)"
COPY app.py .
CMD ["python", "app.py"]
