import json
import random
import sys
from pathlib import Path

import redis
from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "day33"))
from models import Book, engine

r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)

def query_book_from_db(book_id: int):
    """复用 D033 的 ORM 查询。注意返回值是 dict，不是 ORM 对象。"""
    with Session(engine) as sess:
        book = sess.get(Book, book_id)
        if book is None:
            return None
        return {
            "book_id": book.book_id,
            "isbn": book.isbn,
            "title": book.title,
            "author": book.author,
            "category": book.category,
            "price": book.price,
            "total_copies": book.total_copies,
        }

def _dumps(obj) -> str:
    """Decimal 不能直接 JSON 序列化，统一转成字符串保留精度"""
    return json.dumps(obj, ensure_ascii=False, default=str)

def get_book(book_id: int):
    key = f"book:{book_id}"

    # ① 先查缓存
    cached = r.get(key)
    if cached is not None:
        if cached == "__NULL__":
            return None          # ② 缓存空值，直接返回
        return json.loads(cached)

    # ③ 缓存没有，查库
    book = query_book_from_db(book_id)    # 富有 D033 的 ORM 查询

    if book is None:
        r.set(key, "__NULL__", ex=60)     # 空值缓存 60 秒，防穿透
        return None

    # ④ 回填缓存，TTL 加随机抖动防雪崩
    ttl = 300 + random.randint(-60, 60)
    r.set(key, _dumps(book), ex=ttl)
    return book
