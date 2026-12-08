1. 装好 Redis，redis-cli ping 回 PONG，截图 INFO server 里的版本号。
```
brew services start redis          # Mac：开机自启 + 立刻启动
redis-cli ping                     
redis-cli INFO server | grep redis_version
redis-cli INFO server | grep os
```
```
PONG
redis_version:8.12.0
os:Darwin 27.2.0 arm64
```

2. 五种结构各敲一遍：String 计数器、Hash 存一个读者、List 存最新 3 条借阅、Set 存两本书的标签并求交集、ZSet 建一个借阅榜。把命令和输出抄进笔记。

3. 用 SET ... EX 10 建一个 key，每隔 3 秒 TTL 一次，记下 4 个数字。过期后再 TTL，看返回什么。
```
SET stock:2 5 EX 10
TTL stock:2
# 等 3 秒
TTL stock:2
# 等 3 秒
TTL stock:2
# 等 3 秒
TTL stock:2
# 等 3 秒
TTL stock:2
GET stock:2
```
```
OK
(integer) 10
(integer) 7
(integer) 4
(integer) 1
(integer) -2
(nil)
```

- 对照组：
```
SET tmp hello
TTL tmp
```
```
OK
(integer) -1
```

4. 把 maxmemory 设成 100mb、maxmemory-policy 设成 allkeys-lru，然后循环写入大量 key 直到触发淘汰，观察 INFO stats 里的 evicted_keys。记得实验完改回去。
- 改前确认默认值
`CONFIG GET maxmemory`：
```
1) "maxmemory"
2) "0"
```
`CONFIG GET maxmemory-policy`：
```
1) "maxmemory-policy"
2) "noeviction"
```
- 设置
```
CONFIG SET maxmemory 100mb
CONFIG SET maxmemory-policy allkeys-lru
CONFIG GET maxmemory
CONFIG GET maxmemory-policy
INFO stat | grep evicted_keys
```
```
OK
OK
1) "maxmemory"
2) "104857600"
1) "maxmemory-policy"
2) "allkeys-lru"
(empty)
```
- 实验：造 100 万次 SET，值 1KB，key 随机后缀 → 很快撑爆 100MB
`redis-benchmark -n 1000000 -d 1024 -t set -r 1000000 -q`
SET: 246244.78 requests per second, p50=0.111 msec
- 实验结果：
```
INFO stats | grep evicted_keys
INFO memory | grep used_memory_human
DBSIZE
```
```
evicted_keys:851056
used_memory_human:99.91M
(integer) 76078
```
- 改回原来的设置
```
redis-cli CONFIG SET maxmemory 0
redis-cli CONFIG SET maxmemory-policy noeviction
redis-cli CONFIG REWRITE
redis-cli CONFIG GET maxmemory
redis-cli CONFIG GET maxmemory-policy
```
```
OK
OK
OK
1) "maxmemory"
2) "0"
1) "maxmemory-policy"
2) "noeviction"
```

5. 用 Python 复现穿透：循环查 1000 个不存在的 book_id，用 r.info("stats")["keyspace_hits"] 和 keyspace_misses 统计命中率。然后加上空值缓存，再跑一次，对比命中率。
   `python3 p5_penetration.py`
   ```
   无空值缓存: 命中 0 / 未命中 1000 / 命中率 0.0%
   有空值缓存: 命中 997 / 未命中 3 / 命中率 99.7%
   ```

6. 把 D033 的 ORM 查询包上缓存（第 6 节的代码），打印两次查询的耗时。注意 price 是 Decimal，看看序列化有没有报错。
   `python3 p6_orm_cache.py`
   ```
   第 1 次 db     16.071 ms  price=Decimal('23.00')
   第 2 次 cache   0.133 ms  price=Decimal('23.00')
   ```

7. 用 ZSET 做「本日借阅榜」：每次借书 ZINCRBY，然后 ZREVRANGE 取前 3。再实现「本周榜」——用 ZUNIONSTORE 合并 7 天。
```
# 每次借书，给当天榜单加分
ZINCRBY book:hot:2026-12-08 1 2
ZINCRBY book:hot:2026-12-08 1 2
ZINCRBY book:hot:2026-12-08 1 5
ZINCRBY book:hot:2026-12-08 1 3
ZREVRANGE book:hot:2026-12-08 0 2 WITHSCORES

# 合并最近 7 天，得到周榜（AGGREGATE SUM = 一周累计）
ZUNIONSTORE book:hot:week 7 book:hot:2026-12-02 book:hot:2026-12-03 book:hot:2026-12-04 book:hot:2026-12-05 book:hot:2026-12-06 book:hot:2026-12-07 book:hot:2026-12-08 AGGREGATE SUM

# 8 天，留一天余量
EXPIRE book:hot:week 691200
TTL book:hot:week
ZREVRANGE book:hot:week 0 -1 WITHSCORES
```
```
"1"
"2"
"1"
"1"
1) "2"
2) "2"
3) "5"
4) "1"
5) "3"
6) "1"
(integer) 3
(integer) 1
(integer) 691069
1) "2"
2) "2"
3) "5"
4) "1"
5) "3"
6) "1"
```

8. 把今天所有代码整理成 day34/ 下三个文件：basic.py（五种结构）、cache.py（图书缓存）、hot_rank.py（排行榜）。D035 的小项目会把这三个合起来。
```
cd /Users/loogn/python-learn/02_practice_and_note/day34
/Users/loogn/python-learn/.venv/bin/python basic.py
/Users/loogn/python-learn/.venv/bin/python cache.py
/Users/loogn/python-learn/.venv/bin/python hot_rank.py
```
