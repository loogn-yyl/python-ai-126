# deps.py
from typing import Generator
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, Query, Path

from db import SessionLocal
from cache import cache
from models import Reader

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
