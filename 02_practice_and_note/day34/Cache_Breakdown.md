# ② 击穿：一个热点 key 过期的那一瞬间
```
import json, redis, time

r = redis.Redis(decode_responses=True)

def get_book_with_lock(book_id: int):
    key = f"book:{book_id}"
    cached = r.get(key)
    if cached:
        return json.loads(cached)

    # 抢锁：SET NX 是「不存在才设置」，原子操作
    lock_key = f"lock:{key}"
    got_key = r.set(lock_key, "1", nx=True, ex=10)

    if got_key:
        try:
            data = query_book_from_db(book_id)    # 只有拿到锁的这一个去查库
            r.set(key, json.dumps(data), ex=30)
            return data
        finally:
            r.delete(lock_key)
    else:
        # 没抢到锁，等一小会，然后重试读缓存
        time.sleep(0.05)
        cached = r.get(key)
        if cached:
            return json.loads(cached)
        return query_book_from_db(book_id)      # 兜底：超时直接查库
```
