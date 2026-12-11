# cache.py
import json
import random
import time

import redis

from config import CACHE_JITTER, CACHE_TTL, KEY_PREFIX, NULL_TTL, REDIS_URL

NULL_MARK = "__NULL__"          # 空值缓存的占位符，防穿透


class Cache:
    def __init__(self, url=REDIS_URL):
        # decode_responses=True：取回来是 str 不是 bytes，省掉到处 .decode()
        self.r = redis.Redis.from_url(url, decode_responses=True)

    @staticmethod
    def _k(key: str) -> str:
        return f"{KEY_PREFIX}{key}"

    def get(self, key: str):
        """返回 (是否命中, 值)。命中空值缓存时值为 None。"""
        raw = self.r.get(self._k(key))
        if raw is None:
            return False, None
        if raw == NULL_MARK:
            return True, None          # 命中，但确实没有这条数据
        return True, json.loads(raw)

    def set(self, key: str, value, ttl: int = CACHE_TTL):
        # 抖动：300 → 300~360 之间随机，避免同批 key 同时过期（防雪崩）
        real_ttl = ttl + random.randint(0, CACHE_JITTER)
        self.r.set(self._k(key), json.dumps(value, ensure_ascii=False),
                   ex=real_ttl)
        return real_ttl

    def set_null(self, key: str):
        """缓存一个「不存在」，TTL 要短——否则数据后来真有了也读不到。"""
        self.r.set(self._k(key), NULL_MARK, ex=NULL_TTL)

    def delete(self, *keys: str):
        if keys:
            return self.r.delete(*[self._k(k) for k in keys])
        return 0

    def delete_pattern(self, pattern: str):
        """用 SCAN 不用 KEYS——KEYS 会阻塞整个 Redis。"""
        n = 0
        for k in self.r.scan_iter(match=self._k(pattern), count=100):
            self.r.delete(k)
            n += 1
        return n

    def lock(self, name: str, ttl: int = 10) -> bool:
        """抢锁：key 不存在才设置成功，这个判断是原子的。防击穿用。"""
        return bool(self.r.set(self._k(f"lock:{name}"), "1", nx=True, ex=ttl))

    def unlock(self, name: str):
        self.r.delete(self._k(f"lock:{name}"))

    def zincrby(self, key: str, amount: int, member: str) -> float:
        """ZSET 自增。必须走 _k()，否则这个 key 不带前缀，delete_pattern 永远扫不到。"""
        return self.r.zincrby(self._k(key), amount, member)
    
    def ztop(self, key: str, n: int = 5):
        """取前 n 名，分数从高到低。"""
        raw = self.r.zrevrange(self._k(key), 0, n - 1, withscores=True)
        return [(m, float(s)) for m, s in raw]

    def wait_and_retry(self, key: str, tries: int = 20, gap: float = 0.05):
        """没抢到锁的请求：小睡一下再读缓存。返回 (是否命中, 值)。

        必须把「命中」和「值」一起返回——因为命中空值缓存时值是 None，
        只看值分不出「等到了但没有这条数据」和「一直没等到」。
        """
        for _ in range(tries):
            time.sleep(gap)
            hit, val = self.get(key)
            if hit:
                return True, val
        return False, None



cache = Cache()
