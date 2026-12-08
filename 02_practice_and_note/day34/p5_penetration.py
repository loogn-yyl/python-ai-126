# 用 Python 复现穿透：循环查 1000 个不存在的 book_id，用 r.info("stats")["keyspace_hits"] 和 keyspace_misses 统计命中率。然后加上空值缓存，再跑一次，对比命中率。
import redis
import random

r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)
NULL = "__NULL__"

IDS = [1500, 1501, 1502]    # 3 个库里没有的 id
REQUESTS = 1000

def hit_rate():
    hit, miss = r.info("stats")["keyspace_hits"], r.info("stats")["keyspace_misses"]
    total = hit + miss
    return f"命中 {hit} / 未命中 {miss} / 命中率 {hit/total:.1%}" if total else "无请求"

def loan_from_db(book_id):
    """真实场景换成 SQL；这里直接返回 None，代表「库里没有这本书」。"""
    return None

def get_no_null(book_id):
    """阶段一：查不到就什么都不写 —— 同一个 id 查几次就查几次库。"""
    key = f"book:{book_id}"
    cached = r.get(key)
    if cached:
        return cached
    return loan_from_db(book_id)

def get_with_null(book_id):
    """阶段二：查不到也把「没有」这个事实缓存起来。"""
    key = f"book:{book_id}"
    cached = r.get(key)
    if cached == NULL:            # ★ 先判哨兵，它不能进 json.loads
        return None
    if cached:
        return cached
    data = loan_from_db(book_id)
    if data is None:
        r.set(key, NULL, ex=60)
    return data

def run(fn, label):
    random.seed(42)               # 固定种子，每次跑出来的数是同一个
    r.delete(*[f"book:{i}" for i in IDS])
    r.config_resetstat()          # ★ 只清计数，不删任何数据
    for _ in range(REQUESTS):
        fn(random.choice(IDS))    # 1000 个请求全打在这 3 个不存在的 id 上
    print(f"{label}: {hit_rate()}")

run(get_no_null, "无空值缓存")
run(get_with_null, "有空值缓存")
