import sys
from pathlib import Path

import redis
from sqlalchemy import select
from sqlalchemy.orm import Session

r = redis.Redis(decode_responses=True)
KEY = "book:hot"

def add_borrow(book_id: int, delta: int = 1) -> float:
    """每次借阅，给这本书加分。ZINCRBY 是原子操作，并发下不会丢分数。"""
    return r.zincrby(KEY, delta, str(book_id))

def top_n(n: int = 10):
    """取前 n 名，返回 [(book_id, 分数), ...]，分数高的在前。"""
    return r.zrange(KEY, 0, n - 1, desc=True, withscores=True)

def rank_of(book_id: int):
    """某个 book 的排名（从 1 开始；不存在返回 None）"""
    pos = r.zrevrank(KEY, str(book_id))
    return None if pos is None else pos + 1

def name_of(book_ids):
    """把 book_id 换成书名，复用 day33 的 models。"""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "day33"))
    from models import Book, engine
    with Session(engine) as sess:
        rows = sess.execute(
            select(Book).where(Book.book_id.in_(book_ids))
        ).scalars().all()
        return {b.book_id: b.title for b in rows}
    