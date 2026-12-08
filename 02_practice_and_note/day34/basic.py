# day34/basic.py
"""五种数据结构各一小段：跑一遍，建立「什么场景选哪个」的直觉。

运行：python basic.py     需要本机 Redis 已启动（redis-cli ping 回 PONG）

所有 key 都加了 demo: 前缀 —— 这个文件只做演示，不该碰 cache.py 里真实的 book:2。
"""
import redis

r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)


def demo_string():
    """String：一个 key 一个值。缓存 JSON、计数器、分布式锁都靠它。"""
    print("=" * 50)
    print("① String")
    r.delete("demo:book:2", "demo:visits")

    # 缓存一段 JSON：值就是普通字符串，Redis 不关心里面是什么
    r.set("demo:book:2", '{"title":"三体","price":"23.00"}')
    print("GET demo:book:2 ->", r.get("demo:book:2"))
    print("TTL demo:book:2 ->", r.ttl("demo:book:2"), "（-1 = 没设过期，-2 = key 不存在）")

    # 计数器：INCR 是原子操作，一千个并发同时加也不会算错
    r.set("demo:visits", 0)
    r.incr("demo:visits")
    r.incrby("demo:visits", 5)
    v = r.get("demo:visits")
    print(f"INCR/INCRBY  -> {v!r}  类型 {type(v).__name__}（是字符串，不是数字）")


def demo_hash():
    """Hash：一个 key 里放多个字段。适合「经常只改其中几个字段」的对象。"""
    print("=" * 50)
    print("② Hash")
    r.delete("demo:user:5")
    r.hset("demo:user:5", mapping={"name": "张三", "phone": "13800001111", "level": 3})
    print("HGET name    ->", r.hget("demo:user:5", "name"))
    print("HGETALL      ->", r.hgetall("demo:user:5"))
    r.hincrby("demo:user:5", "level", 1)
    print("HINCRBY 1    ->", r.hget("demo:user:5", "level"), "（只改一个字段，一条命令）")


def demo_list():
    """List：有序、两端进出。最新列表、简单队列。"""
    print("=" * 50)
    print("③ List")
    r.delete("demo:news")
    r.lpush("demo:news", "文章A")
    r.lpush("demo:news", "文章B")
    print("LRANGE 0 -1  ->", r.lrange("demo:news", 0, -1), "（后推的排前面）")
    print("LLEN         ->", r.llen("demo:news"))
    r.ltrim("demo:news", 0, 99)
    print("LTRIM 0 99   -> OK，只留最新 100 条，更老的自动丢")


def demo_set():
    """Set：无序、自动去重。标签、共同好友、去重统计。"""
    print("=" * 50)
    print("④ Set")
    r.delete("demo:tags:2", "demo:tags:3")
    r.sadd("demo:tags:2", "科幻", "中国", "长篇", "科幻")   # 故意加两次「科幻」
    r.sadd("demo:tags:3", "科幻", "中国", "长篇")
    print("SCARD        ->", r.scard("demo:tags:2"), "（给了 4 个，只存了 3 个）")
    # Set 的顺序不保证，打印前先 sorted 才是可复现的
    print("SINTER       ->", sorted(r.sinter("demo:tags:2", "demo:tags:3")))
    print("SDIFF        ->", sorted(r.sdiff("demo:tags:2", "demo:tags:3")), "（空 = 两边完全一样）")


def demo_zset():
    """ZSet：带分数的有序集合。排行榜、延时队列。"""
    print("=" * 50)
    print("⑤ ZSet")
    r.delete("demo:rank")
    r.zadd("demo:rank", {"2": 3, "3": 2, "10": 1})
    r.zincrby("demo:rank", 1, "2")
    print("ZREVRANGE 0 2 ->", r.zrange("demo:rank", 0, 2, desc=True, withscores=True))
    print("ZSCORE 2      ->", r.zscore("demo:rank", "2"), "（float，不是字符串）")
    print("ZRANK 2       ->", r.zrank("demo:rank", "2"), "（升序，从 0 起算）")


if __name__ == "__&#8203;main__":
    demo_string()
    demo_hash()
    demo_list()
    demo_set()
    demo_zset()
    print("=" * 50)
    print("五种结构过完。下一个文件 cache.py 用 String 做真正的缓存。")
