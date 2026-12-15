# deps.py
from typing import Generator
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, Query, Path
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

from db import SessionLocal
from cache import cache
from models import Reader
from security import ALGO, SECRET

bearer = HTTPBearer(auto_error=False)

class Pagination:
    def __init__(self, page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100)):
        self.page = page
        self.size = size
        self.offset = (page - 1) * size

def get_db() -> Generator[Session, None, None]:
    """FastAPI 依赖：请求进来 open，请求结束 close（连接归还池）。"""
    print("[session] open")
    db = SessionLocal()
    try:
        yield db
    finally:
        print("[session] close")
        db.close()

def get_reader(reader_id: int = Path(..., ge=1), db: Session = Depends(get_db)):
    reader = db.get(Reader, reader_id)
    if reader is None:
        raise HTTPException(status_code=404, detail=f"reader_id={reader_id} 不存在")
    return reader

def get_cache():
    return cache

def get_current_reader(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Reader:
    if cred is None:
        raise HTTPException(401, "缺少 token",
                            headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(cred.credentials, SECRET, algorithms=[ALGO])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "token 已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "token 无效")

    reader = db.get(Reader, int(payload["sub"]))
    if reader is None:
        raise HTTPException(401, "这个用户已经不存在了")
    return reader
