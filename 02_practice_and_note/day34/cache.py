"""图书查询缓存：空值防穿透 + 互斥锁防击穿 + 抖动 TTL 防雪崩。

运行：python cache.py
前提：MySQL 里有 bookloop 库、隔壁 day33/ 下有 models.py
"""
import json
import random
import sys
import time
from pathlib import Path

import redis
from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "day33"))
from models import Book, engine

r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)

NULL = "__NULL__"    # 空值哨兵，防穿透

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

class Cache:
    """带前缀的通用缓存。prefix 决定 key 长什么样：Cache("book") → book:2。"""
    def __init__(self, perfix, ttl=300, jitter=60, lock_ex=10):
        self.perfix = perfix
        self.ttl = ttl
        self.jitter = jitter
        self.lock_ex = lock_ex

    def key(self, ident):
        return f"{self.perfix}:{ident}"

    def get(self, ident):
        """命中返回数据；没有、或者是空值哨兵，都返回 None。"""
        raw = r.get(self.key(ident))
        if raw is None or raw == NULL:
            return None
        return json.loads(raw)

    def set(self, ident, obj):
        """回填。TTL 加随机抖动，免得一大批 key 同一秒集体过期。"""
        ttl = max(1, self.ttl + random.randint(-self.jitter, self.jitter))
        r.set(self.key(ident), _dumps(obj), ex=ttl)
        return ttl

    def delete(self, ident):
        return r.delete(self.key(ident))

    def get_or_load(self, ident, loader):
        """缓存优先 → 抢锁回源 → 放锁。返回 (数据, 来源)。"""
        raw = r.get(self.key(ident))
        if raw is not None:
            if raw == NULL:
                return None, "null"
            return json.loads(raw), "cache"
        
        # SET NX：key 不存在才设置成功，是原子的，一千个并发只有一个抢到
        lock_key = f"lock:{self.key(ident)}"
        got_lock = r.set(lock_key, "1", nx=True, ex=self.lock_ex)

        if not got_lock:
            # 没抢到锁：别人正在回源，等一下再读缓存
            time.sleep(0.05)
            raw = r.get(self.key(ident))
            if raw is not None:
                if raw == NULL:
                    return None, "null"
                return json.loads(raw), "cache"
            return loader(ident), "db-noLock"      # 兜底：锁超时了就直接查

        try:
            data = loader(ident)
            if data is None:
                r.set(self.key(ident), NULL, ex=60)    # 空值缓存 60 秒
                return None, "db-null"
            self.set(ident, data)
            return data, "db"
        finally:
            r.delete(lock_key)                         # 无论成败都要放锁

book_cache = Cache("book", ttl=300, jitter=60)

def get_book(book_id: int):
    """便利函数：返回 dict 或 None，和 D033 的 orm_crud 行为一致。"""
    data, _src = book_cache.get_or_load(book_id, query_book_from_db)
    return data

if __name__ == "__main__":
    book_cache.delete(2)
    t0 = time.perf_counter()
    data, src = book_cache.get_or_load(2, query_book_from_db)
    t1 = time.perf_counter()
    data2, src2 = book_cache.get_or_load(2, query_book_from_db)
    t2 = time.perf_counter()

    title = data["title"] if data else "<库里没有这本书>"
    print(f"第一次 {src:9s} {(t1 - t0) * 1000:8.2f} ms  title={title}")
    print(f"第二次 {src2:9s} {(t2 - t1) * 1000:8.2f} ms  title={title}")

    raw = r.get("book:2")
    shown = (raw[:60] + "...") if raw and len(raw) > 60 else raw
    print("\nRedis 里实际存的是：")
    print(" ", shown)
    print("\n第二次应该是 cache，且快一个数量级；如果两次都是 db，说明写入失败了。")
    