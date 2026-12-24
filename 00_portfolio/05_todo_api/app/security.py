# security.py —— 全是纯函数，不碰数据库、不碰 HTTP
import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt

from config import JWT_EXPIRE_MINUTES, JWT_SECRET

PBKDF2_ROUNDS = 260_000


def hash_password(pwd: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", pwd.encode(), salt, PBKDF2_ROUNDS)
    return f"{salt.hex()}${dk.hex()}"


def verify_password(pwd: str, stored: str) -> bool:
    try:
        salt_hex, hash_hex = stored.split("$", 1)
    except ValueError:          # 库里的值格式不对，当校验失败处理
        return False
    dk = hashlib.pbkdf2_hmac(
        "sha256", pwd.encode(), bytes.fromhex(salt_hex), PBKDF2_ROUNDS
    )
    return hmac.compare_digest(dk.hex(), hash_hex)


def create_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)          # 必须 UTC，不能用 now()
    payload = {
        "sub": str(user_id),                  # 必须是字符串
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    # algorithms 必须显式给：不给的话老版本 PyJWT 会信任 header 里的 alg，
    # 攻击者把 alg 改成 none 就能绕过签名（算法混淆攻击）
    return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])