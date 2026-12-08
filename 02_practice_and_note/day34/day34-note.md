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

## TTL —— 过期
- `SET stock:2 5 EX 10` —— 设置期限 10s
- `TTL stock:2` —— 还剩多长时间 —— TTL 返回 -1 = 没设过期，-2 = key 不存在，这两个别搞混
- `EXPIRE stock:2 60` —— 改成 1 分钟
- `PERSIST stock:2` —— 取消过期，变成永久
- 过期不是到点就删：惰性删除 + 定期抽样删除，所以 TTL 到 0 之后 key 还可能占一小会儿内存

## 设置内存
- `CONFIG GET maxmemory` —— 默认配置 0，不限制     
  `CONFIG GET maxmemory-policy` —— 默认配置 noeviction，不淘汰
- 默认 maxmemory=0 + noeviction = 会吃满内存然后 OOM，缓存必须改 allkeys-lru（最久没被访问）
- 修改配置：
  ```
  CONFIG SET maxmemory 100mb
  CONFIG SET maxmemory-policy allkeys-lru
  CONFIG REWRITE
  ```

## 穿透、击穿、雪崩
- 穿透 = 数据不存在（缓存空值 / 布隆过滤器）    
  解法：缓存空值 OR 布隆过滤器
- 击穿 = 一个热点 key 过期（互斥锁 SET NX / 逻辑过期）      
  解法：互斥锁 OR 逻辑过期（value 里带一个 expire_at 字段）
- 雪崩 = 一批 key 同时过期（TTL 加随机抖动）

## Redis 返回值速查（最容易记错的一张表）

| 命令 | 返回什么 | 例子 |
| --- | --- | --- |
| `SET` | `OK` | 不是 `(integer) 1` |
| `INCR` / `INCRBY` / `HINCRBY` | integer，新值 | `(integer) 6` |
| `HSET` | integer = **新增**的字段数（覆盖已有字段算 0） | 3 个新字段 → `(integer) 3` |
| `LPUSH` | integer = 插入后的**长度** | `(integer) 3` |
| `SADD` | integer = **实际新增**的成员数（重复的不算） | 加 `科幻 中国 长篇 科幻` → 3 |
| `ZADD` | integer = 新增成员数 | `(integer) 3` |
| `ZINCRBY` | **bulk string，带引号的字符串** | `"4"`，不是 `4` |
| `ZUNIONSTORE` | integer = **目标 key 的成员数** | 7 个日榜合并 → 4 |
| `EXPIRE` | integer：1 成功 / 0 key 不存在，**从不返回 TTL** | `(integer) 1` |
| `TTL` | integer：-1 不过期 / -2 不存在 | `(integer) 8` |
| `DEL` | integer，**按 key 计数**（zset 有 50 个成员也只算 1） | `(integer) 1` |

## 今天踩的坑（全部是实跑撞出来的）
1. `ZUNIONSTORE ... \`（反斜杠续行）→ `ERR syntax error`，下一条 → `ERR unknown command`。**`\`、`|`、`*`、`$变量` 全是 shell 的功能**，进了 `redis-cli`（提示符 `127.0.0.1:6379>`）、`mysql>`、`>>>` 之后一律失效，会被原样当参数。判据：先看提示符是 `$`/`%` 还是 `6379>`。
2. `EXPIRE book:hot:week 691200` 连敲两次都回 `(integer) 1` → EXPIRE 回的是「设置成功没有」，不是 TTL。而且**重复 EXPIRE 是「从现在重新数」不是叠加**——每次访问都 EXPIRE 一遍，key 就永不过期（缓存泄漏的经典成因）。
3. `ZINCRBY` 回 `"1"`、`"2"` 带引号 → 它是 bulk string，要 `int()` 才当数字用。
4. `FLUSHDB` 之后 `keyspace_hits` 一点没少 → 计数器是累计值，只有 `CONFIG RESETSTAT` 清得掉。
5. `json.loads("__NULL__")` → `JSONDecodeError: Expecting value: line 1 column 1 (char 0)`；`"__NULL__"` 是 truthy，`if cached:` 挡不住它。**先判 `cached == NULL`，再判 `if cached:`**。这个 bug 只在「查不存在的 id，并且查第二次」时爆，正常 id 全好，很难测出来
6. `from_cache()` 定义了从来没调用 → `price` 一直是 str，后面所有 Decimal 判断全失效。
7. `daily_key(x).isoformat()` → `AttributeError: 'str' object has no attribute 'isoformat'`：`daily_key()` 返回的是 f-string，`.isoformat()` 得作用在日期上、再传进去。
8. 第 5 题两阶段用了同一个实现、又用 `flushdb()` 清计数 → `0.0%` vs `0.0%`，数字漂亮但实验是假的。
9. 从聊天窗口复制 `if __name__ == "__main__":` → `__` 被当成加粗语法，插进 7 个字符的 `&#8203;`；`py_compile` **不报错**（它是合法字符串字面量），运行**退出码 0、一行输出都没有**。「脚本跑了没反应」第一怀疑对象就是这行。所以代码一律从文件复制，别从聊天窗口复制
10. Decimal 不能 json.dumps → default=str（读回来仍是 str，要继续算钱得手动转回 Decimal）
11. 判断缓存「有没有」用 `is not None` 而不是 `if cached`（0、空串都是 falsy）；**但用了空值哨兵就必须先把 `== NULL` 判掉**，否则哨兵照样进 `json.loads` 崩掉
12. 笔记和教材里的耗时必须是同一台机器实测：`0.74ms` 那类数字是估出来的，真机第一次是 12~15ms（建连），热态才是 1.19ms。**换环境就换数字，别抄**

## 收尾自查

- `redis-cli ping` 回 `PONG`；`INFO server` 的 `redis_version` 是**服务端** 8.12.0，`python -c "import redis; print(redis.__version__)"` 是**客户端** redis-py 8.2.0，两个版本号可以完全不同
- 五种结构每种至少一条命令 + 输出
- `TTL book:2` 是正数，且**不是整数 300**（抖动的证据；永远 300 说明 jitter 没写对）
- 能不看笔记说清：**穿透 = 数据本来不存在、击穿 = 一个热点 key 过期、雪崩 = 一批 key 同时过期**
- 实验完 `maxmemory` 已改回 `0`、`maxmemory-policy` 已改回 `noeviction`
