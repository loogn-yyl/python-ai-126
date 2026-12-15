# security.py
import hashlib
import hmac
import os
import jwt
from datetime import datetime, timedelta, timezone

ITERATIONS = 260_000

SECRET = "换成自己的随机串，别提交到 git"
ALGO = "HS256"
TOKEN_HOURS = 2
# TOKEN_HOURS = 0     # 练习 6 临时改为 0

def hash_password(pwd: str) -> str:
    """返回 盐$ 哈希，两段都是 hex。盐必须是随机的。"""
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", pwd.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${dk.hex()}"

def verify_password(pwd: str, stored: str) -> bool:
    """比对时用原来的盐重新算一遍。"""
    if not stored or "$" not in stored:
        return False
    salt_hex, hash_hex = stored.split("$")
    dk = hashlib.pbkdf2_hmac("sha256", pwd.encode(), bytes.fromhex(salt_hex), ITERATIONS)
    # 必须用 compare_digest，不能用 ==，防时序攻击
    return hmac.compare_digest(dk.hex(), hash_hex)

def create_token(reader_id: int) -> str:
    payload = {
        "sub": str(reader_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS),
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)
