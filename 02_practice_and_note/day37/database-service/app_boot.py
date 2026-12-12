"""启动探针 app_boot.py：打印连接信息、试连一次数据库、然后常驻"""
import os
import sys
import time
import pymysql
import signal

host = os.getenv("DB_HOST", "127.0.0.1")
port = int(os.getenv("DB_PORT", "3306"))
user = os.getenv("DB_USER", "root")
password = os.getenv("DB_PASS", "")
db = os.getenv("DB_NAME", "library_service")

print(f"[boot] connecting to {host}:{port}/{db} ...", flush=True)
try:
    conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db, connect_timeout=3)
    with conn.cursor() as cur:
        cur.execute("SELECT 1")
    conn.close()
    print("[boot] db connected, app ready", flush=True)
except Exception as e:
    print(f"[boot] db connection failed: {e}", flush=True)
    sys.exit(1)

def _on_term(signum, frame):
    print("[boot] got SIGTERM, exit gracefully", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, _on_term)

while True:
    time.sleep(3600)
