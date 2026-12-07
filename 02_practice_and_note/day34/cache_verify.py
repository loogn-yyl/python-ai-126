# 执行：/Users/loogn/python-learn/.venv/bin/python cache_verify.py
import time
import redis
from cache import get_book

redis.Redis(decode_responses=True).delete("book:2")

t0 = time.perf_counter()
get_book(2)
t1 = time.perf_counter()
get_book(2)
t2 = time.perf_counter()

print(f"第一次 {(t1-t0)*1000:.2f} ms")
print(f"第二次 {(t2-t1)*1000:.2f} ms")
