# D034 Redis 与缓存

## redis 信息
- `redis-cli ping` → `PONG`
- `redis-cli INFO server | grep redis_version` → `redis_version:8.12.0`
  `redis-cli INFO server | grep os`            → `os:Darwin 27.2.0 arm64`

## 五种结构：String(缓存/计数) Hash(对象字段) List(最新列表) Set(去重/交并) ZSet(排行榜)
`redis-cli --raw`
| 命令 | 输出 |
| --- | --- |
| String | - |
| `SET book:2 '{"title":"三体","price":"23.00"}'` | OK |
| `GET book:2` | `"{\"title\":\"\xe4\xb8\x89\xe4\xbd\x93\",\"price\":\"23.00\"}"` → 三体 |
| `SET visits 0` | OK |
| `INCR visits` | (integer) 1 |
| `INCRBY visits 5` | (integer) 6 |
| `GET visits` | "6" |
| Hash | - |
| `HSET user:5 name 张三 phone 13800001111 level 3` | 3 |
| `HGET user:5 name` | 张三 |
| `HGETALL user:5` | `name\n张三\nphone\n13800001111\nlevel\n3` |
| `HINCRBY user:5 level 1` | 4 |
| List | - |
| `LPUSH news:latest '文章A'` | 1 |
| `LPUSH news:latest '文章B'` | 2 |
| `LRANGE news:latest 0 -1` | `文章B\n文章A` |
| `LLEN news:latest` | 2 |
| `LTRIM news:latest 0 99` | OK |
| Set | - |
| `SADD book:2:tags 科幻 中国 长篇 科幻` | 3 |
| `SMEMBERS book:2:tags` | `科幻\n中国\n长篇` |
| `SCARD book:2:tags` | 3 |
| `SADD book:3:tags 科幻 中国 长篇` | 3 |
| `SINTER book:2:tags book:3:tags` | `科幻\n中国\n长篇` |
| `SDIFF  book:2:tags book:3:tags` | （空） |
| ZSet | - |
| `ZADD book:hot 3 2 2 3 1 10` | 3 |
| `ZINCRBY book:hot 1 2` | 4 |
| `ZREVRANGE book:hot 0 2 WITHSCORES` | 2 4 3 2 10 1 |
| `ZSCORE book:hot 2` | 4 |
| `ZRANK book:hot 2` | 2 |


- TTL 返回 -1 = 没设过期，-2 = key 不存在，这两个别搞混
- 过期不是到点就删：惰性删除 + 定期抽样删除
- 默认 maxmemory=0 + noeviction = 会吃满内存然后 OOM，缓存必须改 allkeys-lru
- 穿透 = 数据不存在（缓存空值 / 布隆过滤器）
- 击穿 = 一个热点 key 过期（互斥锁 SET NX / 逻辑过期）
- 雪崩 = 一批 key 同时过期（TTL 加随机抖动）
- Decimal 不能 json.dumps → default=str；判断缓存要用 is not None 不能 if cached
- 今天踩的坑：<写真实的>
