# config.py 只做一件事，把环境变量读成变量
import os

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "todo")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "todo_service")

DB_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)

JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))

# 启动就炸，不要等到第一个请求才 500
if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET 没设置。生成一个：python -c "
        "\"import secrets;print(secrets.token_hex(32))\""
    )
if len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET 太短，至少 32 个字符")