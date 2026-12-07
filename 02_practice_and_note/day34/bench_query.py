# 执行：/Users/loogn/python-learn/.venv/bin/python bench_query.py
import time
import redis
from cache import get_book

r = redis.Redis(decode_responses=True)

# 第 0 次：专门热连接池，耗时全是首次建连，直接丢掉
r.delete("book:2")
get_book(2)

for bid in (2, 3):
    r.delete(f"book:{bid}")
    t = time.perf_counter(); get_book(bid)
    print(f"book:{bid}  查库 {(time.perf_counter()-t)*1000:.2f} ms")

    t = time.perf_counter(); get_book(bid)
    print(f"book:{bid}  命中 {(time.perf_counter()-t)*1000:.2f} ms")
