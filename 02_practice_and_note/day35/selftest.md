# 自测 20 题

## 一、SQL 与查询（D029–D031）

1. utf8 和 utf8mb4 差在哪？为什么建表必须用后者？    
   utf8 是历史版本，实际为 utf8mb3 —— 每个字符最多 3 个字节；而Unicode 有一批字符需要 4 个字节，如 emoji等。
2. WHERE price = 0.3 为什么查不到刚存进去的 0.1 + 0.2？     
   因为存进去的浮点类型（DOUBLE），并不完全等于 0.3。     
   解法：金额一律用 `DECIMAL` 或者 用`ABS(price - 0.3) < 0.0001`。
3. COUNT(*)、COUNT(1)、COUNT(列名) 有什么区别？     
   前两个一样，都是数「行数」；第三个是数「这一列非 NULL 的个数」。
4. LIMIT 100000, 20 为什么慢？怎么改？     
   因为 MySQL 必须读出 100000 + 20 行，然后扔掉前 100000 行，才能只返回最后 20 行。    
   改法一：用 WHERE id > 上一页最后一行id；        
   改法二：迟关联：SELECT b.* FROM book b JOIN (SELECT id FROM book ORDER BY id LIMIT 100000, 20) t USING (id) —— 子查询只扫索引、不回表。
5. LEFT JOIN 时，条件写在 ON 和写在 WHERE 有什么不同？     
   ON 只过滤右表，左表不变，匹配不上的补 NULL；   
   WHERE 过滤结果，右表为 NULL 的会删掉。 

## 二、索引与事务（D032）

6. 什么叫「回表」？为什么二级索引查完还要再查一次？     
   二级索引的叶子节点只存「索引列 + 主键」，通过 title 查 price 时，先在 title 索引里找到主键 id，再用这个 id 取整行 —— 这一步就是回表，因此需要查两次。
7. 有复合索引 (a, b, c)，WHERE a=1 AND c=3 能用上 c 吗？     
   不能，根据**最左前缀原则**只能用上 a，必须按顺序使用。
8. EXPLAIN 里 type=index 是不是好事？     
   不是，不是。它比 ALL 好一点，但本质仍是「全扫」——只不过扫的是整棵索引树，而不是整张表。    
   type 从好到坏大致是：system > const > eq_ref > ref > range > index > ALL
9. RR（可重复读）隔离级别靠什么做到「同一事务里读两次结果一样」？     
   靠 **MVCC —— 多版本并发控制**。
10. 为什么 UPDATE book SET stock=0 WHERE title='三体'（title 无索引）会锁全表？     
    因为锁是加在「扫过的索引序列」上的，不是加在「最终匹配行」上。

## 三、Python 操作数据库（D033）

11. pymysql 的占位符是什么？传一个参数要注意什么？    
    `%s`；参数必须写成元组，且要注意逗号。
12. 连 MySQL 8 报 RuntimeError: cryptography is required for sha256_password，缺什么？    
    缺 cryptography 这个包，需要 pip install。
13. with conn: 会关闭连接吗？     
    不会，只管事务，正常结束就 commit，异常就 rollback。
14. 什么是 N+1 问题？两种解法差在哪？       
    查 1 次拿到 N 条主记录，然后在循环里为每条又查了 1 次关联数据——总共 N+1 次查询。     
    两种解法的区别在发几条 SQL：       
    ① joinedload(Book.publisher) → 一条 LEFT OUTER JOIN 全查回来。1 条 SQL。适合「一对多里的对一」（书 → 出版社）；       
    ② selectinload(Book.loans) → 两条 SQL：先查书，再 WHERE book_id IN (...) 批量查借阅。2 条 SQL。适合「一对多」（书 → 多条借阅记录）。
15. session.flush() 和 session.commit() 什么区别？      
    前者只发数据不提交事务，后者先 flush 再 commit。

## 四、Redis 与缓存（D034）

16. TTL 返回 -1 和 -2 分别什么意思？      
    -1 是「key 存在但没设过期」，-2 是「key 不存在」。
17. 为什么生产环境禁用 KEYS *？该用什么？      
    因为 Redis 执行命令是单线程的，而 KEYS 要遍历全部 key，复杂度 O(N)。    
    正确做法是 SCAN：`SCAN 0 MATCH book:* COUNT 100`，它返回「下一批的游标 + 这一批的 key」，每次只扫一小段就返回，不阻塞。写个循环拿着游标一直扫到游标回 0 为止。
18. 缓存穿透、击穿、雪崩分别指什么？各怎么解？      
    穿透 = 数据不存在，解法：缓存空值 或者 布隆过滤器；    
    击穿 = 一个热点 key 过期，解法：互斥锁 SET NX 或者 逻辑过期（value 里带一个 expire_at 字段）     
    雪崩 = 一批 key 同时过期，解法：TTL 加随机抖动。
19. Redis 的 maxmemory 默认值是多少？默认淘汰策略是什么？会有什么后果？       
    maxmemory 默认 0，不限制；maxmemory-policy 默认 noeviction，不淘汰。后果是会吃内存直到把机器吃满。
20. 为什么 key 的 TTL 要加随机抖动？        
    为了防止雪崩。
