# config.py
import os

DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "你的密码")      # 本地开发才这样兜底
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "library_service")   # 别用 bookloop，原因见下面

# 用 pymysql 作为驱动；charset 必须显式写 utf8mb4
DB_URL = (f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}"
          f"/{DB_NAME}?charset=utf8mb4")

REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

KEY_PREFIX = "lib:"          # 所有 key 统一前缀，方便清理和隔离
CACHE_TTL = 300              # 基础 TTL，秒
CACHE_JITTER = 60            # 抖动幅度，防雪崩
NULL_TTL = 60                # 空值缓存的 TTL，防穿透
