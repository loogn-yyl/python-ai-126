# 把 D033 的 ORM 查询包上缓存（第 6 节的代码），打印两次查询的耗时。注意 price 是 Decimal，看看序列化有没有报错。
import json
import time
from decimal import Decimal

import redis
from sqlalchemy import select
from sqlalchemy.orm import Session

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "day33"))
from models import Book, engine

r = redis.Redis(decode_responses=True)
KEY = "book:2"
NULL = "__NULL__"

def to_cache(b: Book) -> dict:
    # Decimal 需要先转字符串，才能 json.dumps
    return {"book_id": b.book_id, "title": b.title, "price": str(b.price)}

def from_cache(d: dict) -> dict:
    d["price"] = Decimal(d["price"])
    return d

def get_book(book_id: int):
    key = f"book:{book_id}"
    cached = r.get(key)
    if cached == NULL:            # ★ 先判哨兵，它不能进 json.loads
        return None, "cache-null"
    if cached:
        return from_cache(json.loads(cached)), "cache"

    with Session(engine) as session:
        b = session.scalars(select(Book).where(Book.book_id == book_id)).first()
        if b is None:
            r.set(key, "__NULL__", ex=60)     # 空值缓存，防穿透
            return None, "db-null"
        data = to_cache(b)

    r.set(key, json.dumps(data), ex=300)
    return from_cache(data), "db"

r.delete(KEY)
for i in range(2):
    t0 = time.perf_counter()
    data, src = get_book(2)
    cost = (time.perf_counter() - t0) * 1000
    print(f"第 {i+1} 次 {src:5s} {cost:7.3f} ms  price={data['price']!r}")
