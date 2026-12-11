FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN python -c "import time; time.sleep(2)"
CMD ["python", "app.py"]
