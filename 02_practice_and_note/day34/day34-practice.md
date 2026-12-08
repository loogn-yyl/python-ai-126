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

**结论**
- `redis_version:8.12.0` 是**服务端**版本；`python -c "import redis; print(redis.__version__)"` 是**客户端 redis-py**（8.2.0）——两个数不一样是正常的，不是装错了
- `brew services start redis` 在 brew 里是**一个动作办两件事**：开机自启 + 立刻启动（不像 systemd 的 enable 和 start 可以拆开）；`stop` 同时也是取消自启
- `stop` 之后 `~/Library/LaunchAgents/` 里的 plist 文件还在，**判断服务在不在只看 `launchctl list | grep redis`**，别看文件

2. 五种结构各敲一遍：String 计数器、Hash 存一个读者、List 存最新 3 条借阅、Set 存两本书的标签并求交集、ZSet 建一个借阅榜。把命令和输出抄进笔记。

**结论**
- 选哪种结构看**「以后怎么问」**，不看数据长什么样：只取值/计数用 String，对象取单字段用 Hash，要「最新 N 条」用 List，要去重和交并集用 Set，要排序榜单用 ZSet
- `SINTER` 的结果是集合，**顺序不保证**，看到 `科幻 / 中国 / 长篇` 只是碰巧
- List 当「最新列表」用**必须配 `LTRIM`**，否则只涨不降；`LTRIM news:latest 0 99` = 只留前 100 条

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

**结论**
- 这份输出把三件事一次答完了：`10 → 7 → 4 → 1`（每 3 秒一档，TTL 向下取整，实测常少 1 秒）、第五次 `-2`（key 已经不存在）、`GET` 回 `(nil)`
- `-1` **不是「刚过期」而是「压根没设过期」**——下面那个对照组 `SET tmp hello` + `TTL tmp` → `-1` 就是这个意思。别把 -1 和 -2 记混
- **重复 `EXPIRE` 是「从现在重新数」，不是叠加**：每次访问都 EXPIRE 一遍，key 就永不过期，这是缓存泄漏最经典的成因
- 过期不是到点就删：**惰性删除（下次访问才判）+ 定期抽样删除**，所以 TTL 归零后 key 还能占一小会儿内存
- 代码块里的 `# 等 3 秒` 是写给你看的：**粘到 zsh 会报 `command not found: #`**（交互模式默认不开 `interactive_comments`），要等就真等 3 秒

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

**结论**
- `INFO stat | grep evicted_keys` 回 `(empty)` 是因为**拼错了**，正确是 `INFO stats`。这不是「没有淘汰」，是那条命令没读到东西
- `evicted_keys: 851056` 是**驱逐次数，不是被赶走的 key 个数**：同一个 key 写进来又赶出去会重复计数。`851056 ÷ 76078 ≈ 11` = 每个还活着的 key 平均被赶过 11 次。Redis 不记「历史写过多少不同的 key」，所以 `evicted + DBSIZE` 没有任何意义
- `used_memory_human 99.91M` 撑满 100M 而不越界；`used_memory_peak` 略超 maxmemory 是正常的。`mem_fragmentation_ratio` 1.5 以下不用管
- 对账工具是 `total_net_input_bytes`：减掉 `100万 × 1024` 的纯数据，剩下 ≈ **45 B/条**，正好是每条 SET 的 RESP 命令头，证明 100 万次真跑满了
- `redis-benchmark` 默认**不用 pipeline**（`avg_pipeline_length: 1.00`），24.6 万 QPS 是一问一答的成绩，不是它的上限
- 淘汰**不把内存还给操作系统**，只是 key 没了；实验完必须 `CONFIG SET maxmemory 0` + `maxmemory-policy noeviction` + `CONFIG REWRITE`，否则以后别的项目跑起来时 key 会被当缓存赶掉

5. 用 Python 复现穿透：循环查 1000 个不存在的 book_id，用 r.info("stats")["keyspace_hits"] 和 keyspace_misses 统计命中率。然后加上空值缓存，再跑一次，对比命中率。
   `python3 p5_penetration.py`
   ```
   无空值缓存: 命中 0 / 未命中 1000 / 命中率 0.0%
   有空值缓存: 命中 997 / 未命中 3 / 命中率 99.7%
   ```

**结论**
- `997 = 1000 − 3`：**3 个 id 各穿透一次**，之后全部命中。空值 TTL 要短（60 秒），否则数据真被创建了也读不到
- 三个必须自己踩一遍的细节：① 两个阶段**不能共用一个函数**（`cache.py` 那版自带空值缓存，拿它当「无空值缓存」的对照组，两阶段结果必然一样，实验白做）② **`FLUSHDB` 清不掉 `keyspace_hits` / `keyspace_misses`**，它们是自启动以来的累计值，只有 `CONFIG RESETSTAT`（`r.config_resetstat()`）或重启才归零，而且 FLUSHDB 会把业务数据一起清掉 ③ 每个 id 只查一次 → 两阶段都是 `0.0%`，得用 `random.choice` 打 3 个 id × 1000 次才叫穿透

6. 把 D033 的 ORM 查询包上缓存（第 6 节的代码），打印两次查询的耗时。注意 price 是 Decimal，看看序列化有没有报错。
   `python3 p6_orm_cache.py`
   ```
   第 1 次 db     16.071 ms  price=Decimal('23.00')
   第 2 次 cache   0.133 ms  price=Decimal('23.00')
   ```

**结论**
- 这次 `16.071 / 0.133`，差 120 倍，**但那个 16 ms 根本不是查询**：它是进程里的第一条 SQL，要付 MySQL 建连（TCP + 认证）+ SQLAlchemy 首次编译方言。`create_engine()` 不建连接，池子是惰性的，**真正发第一条 SQL 时才 connect**
- 热态要看 `bench_query.py`（计时前先跑一次热池）：`book:2` 查库 **1.19** / 命中 **0.12**，`book:3` 是 **0.93 / 0.08**——**约 10 倍才是真数，「缓存快 100 倍」是假象**
- 而且 1.19 ms 里**已经含了互斥锁的 `SET NX` + `DEL` 两次 Redis 往返**，不加锁省掉的就是这两次，不是把耗时降到 0.7 ms
- 只有 10 倍不是几十倍：MySQL 在 127.0.0.1、`book` 只有 12 行、走主键、页全在 InnoDB 缓冲池。换远程库、大表、索引更深，才轮到十几倍
- 两次都是 `Decimal('23.00')` 说明 `from_cache` 真被调用了；**看到 `'23.00'` 带引号就是没调**。写缓存前 `str(b.price)`、读回来 `Decimal(d["price"])`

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

**结论**
- `ZINCRBY` 回的是 `"1"`、`"2"` **带引号**——它是 bulk string，要 `int()` 才当数字用
- `ZREVRANGE ... WITHSCORES` 的输出是「成员、分数」**成对**：`1) "2" 2) "2"` 读作「2 号书 2 分」，不是「1 号 2 分」
- `ZUNIONSTORE` 返回 **3 = 目标 key 的成员数**（不是参数个数）；`AGGREGATE SUM` 是一周累计，`MAX` 是本周最高的那一天
- `EXPIRE 691200` 之后 `TTL` 回 `691069`：**EXPIRE 回 `1`/`0`（设置成功没有），TTL 才是剩余秒数**。而且重复 EXPIRE 是重置不是叠加——那条 `(integer) 1` 不代表「又加了 8 天」
- `ZREVRANK` 原生位次 **0 起算，永远 +1 再用**；3 号书在榜上排第 3，`ZREVRANK` 就回 `2`。不在榜上返回 `None`，不报错
- 同分时方向不同：底层按 `(score, member)` 升序，`ZREVRANGE` 整体倒序 → **同分时 member 也从大到小**（实测 5 号和 3 号同为 1 分，5 号在前）

8. 把今天所有代码整理成 day34/ 下三个文件：basic.py（五种结构）、cache.py（图书缓存）、hot_rank.py（排行榜）。D035 的小项目会把这三个合起来。
```
cd /Users/loogn/python-learn/02_practice_and_note/day34
/Users/loogn/python-learn/.venv/bin/python basic.py
/Users/loogn/python-learn/.venv/bin/python cache.py
/Users/loogn/python-learn/.venv/bin/python hot_rank.py
```

**结论**
- 这三个文件就是 D035 小项目 `database-service` 的零件，**逻辑不用重写**，只是包一层 HTTP 接口
- `day33/` 和 `day34/` 是兄弟目录，Python 只把「脚本所在目录」放进 `sys.path`——`p6_orm_cache.py` 头上那三行 `sys.path.insert(0, .../"day33")` 不能省，否则 `ModuleNotFoundError: No module named 'models'`

---

## 收尾自查

- [x] `redis-cli ping` 回 `PONG`，版本已记（服务端 8.12.0 / 客户端 redis-py 8.2.0）
- [x] 五种结构各至少一条命令 + 输出
- [x] 第 3 题四个数记下来了：`10 → 7 → 4 → 1`，过期后 `-2`
- [x] 第 5 题对比跑出来了：`0.0%` vs `99.7%`
- [x] 第 6 题 `price` 两次都是 `Decimal('23.00')`
- [x] `maxmemory` 已改回 `0`、`maxmemory-policy` 已改回 `noeviction`
- [x] 三个脚本 `basic.py` / `cache.py` / `hot_rank.py` 在真机上跑通
