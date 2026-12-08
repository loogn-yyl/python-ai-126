# 用 Python 复现穿透：循环查 1000 个不存在的 book_id，用 r.info("stats")["keyspace_hits"] 和 keyspace_misses 统计命中率。然后加上空值缓存，再跑一次，对比命中率。
import redis
from cache import get_book

r = redis.Redis(decode_responses=True)

def hit_rate():
    hit, miss = r.info("stats")["keyspace_hits"], r.info("stats")["keyspace_misses"]
    total = hit + miss
    return f"命中 {hit} / 未命中 {miss} / 命中率 {hit/total:.1%}" if total else "无请求"

# 无空值缓存
r.flushdb()
for i in range(1000, 2000):
    get_book(i)
print("无空值缓存：", hit_rate())

# 加上空值缓存
r.flushdb()
for i in range(1000, 2000):
    get_book(i)
print("有空值缓存：", hit_rate())
