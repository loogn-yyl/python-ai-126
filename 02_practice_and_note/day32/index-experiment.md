# D032 索引实验记录

> 环境：Mac / MySQL 26.10.0（Homebrew）/ 库 `bookloop`  
> 数据：`loan_big` 10 万行（造数 SQL 见 D032 第 1 节）`reader_id` 在 1–8 之间均匀，`borrow_date` 覆盖 700 天，`due_date = borrow_date + 14 天`  
> 记录日期：2026-12-05

## 一句话结论

索引把「找行」从扫全表变成走一段路，但**优化器是拿估算的成本去选路的**；估算错了，它就会选错——
同一张表、同样的数据，它自己挑的方案比 `FORCE INDEX` 指的那条慢 **14 倍**。

## 零、先记住这八个判据

| 列              | 怎么读                                                                                                                             |
|-----------------|------------------------------------------------------------------------------------------------------------------------------------|
| `type`          | `ALL` 全表扫 / `index` 扫整棵索引 / `range` 索引范围 / `ref` 等值定位 / `index_merge` 多索引求交                                   |
| `possible_keys` | **有值 = 有得选；`NULL` = 没得选**。有值却没选还要再劈一刀：无 1739 = 太贵放弃，有 1739 = 引擎拒绝                                 |
| `key`           | 实际用了哪棵索引；`NULL` = 没用                                                                                                    |
| `key_len`       | 用上了**几列**：`INT` 4、`DATE` 3、`VARCHAR(20)` utf8mb4 = 20×4+2 = **82**                                                         |
| `rows`          | **估算**要读多少行，不是结果行数；`filtered` 也是估算                                                                              |
| `SHOW WARNINGS` | **`1739` = 索引因类型/排序规则转换而不可用**。`type=ALL` 且 `possible_keys` 有值时，靠它区分「太贵」和「用不了」                   |
| `Extra`         | `Using index` 覆盖不回表 / `Using where` 取到行再筛 / `Using index condition` 索引上筛（ICP） / `Using filesort` 额外排序          |
| `filtered`      | 100% 以下是**猜的比例**，而且是硬编码常数：等值 10.00、范围 50.00、`LIKE '%x%'` 11.11（1/9）。它和 `rows` 相乘就是树形里的估算行数 |

## 一、总览：十四次 EXPLAIN 的十四个结果

| #  | 查的是                                     | type        | key                          | key_len | rows（估） | 真实行数 | 耗时     |
|----|--------------------------------------------|-------------|------------------------------|---------|------------|----------|----------|
| 1  | `reader_id = 5` + `COUNT(*)`，无索引       | ALL         | NULL                         | —       | 9996       | 12500    | 未测     |
| 2  | 同上，加 `idx_loan_reader`                 | ref         | idx_loan_reader              | 4       | 22846      | 12500    | 4.31 ms  |
| 3  | `book` 取 `book_id, title`                 | ref         | idx_book_category            | 82      | 3          | 3        | —        |
| 4  | `book` 只取 `book_id`                      | ref         | idx_book_category            | 82      | 3          | 3        | —        |
| 5  | `reader_id <= 5` + `COUNT(*)`              | range       | idx_loan_reader              | 4       | 49980      | 62500    | 15.2 ms  |
| 6  | `reader_id <= 5` + `SELECT *`              | ALL         | NULL                         | —       | 49980      | 62500    | 28.8 ms  |
| 7  | 三条件，有 `idx_r_date`                    | index_merge | idx_loan_due,idx_loan_reader | 3,4     | 32         | 71       | 3.6 ms   |
| 8  | 三条件，再加 `idx_r_date2`                 | index_merge | idx_loan_due,idx_loan_reader | 3,4     | 32         | 71       | 3.6 ms   |
| 9  | 只留两个等值条件                           | ref         | idx_r_date2                  | 7       | 71         | 71       | —        |
| 10 | 同 7，但 `FORCE INDEX(idx_r_date2)`        | range       | idx_r_date2                  | 10      | 1          | 71       | 0.252 ms |
| 11 | `YEAR` + `MONTH` 双函数                    | ALL         | NULL                         | —       | 99960      | 4290     | 35.9 ms  |
| 12 | 上面同一句改成范围写法                     | range       | idx_loan_borrow              | 3       | 4290       | 4290     | 4.65 ms  |
| 13 | 同 11，但建了函数索引                      | ref         | idx_borrow_ym                | 7       | 4290       | 4290     | —        |
| 14 | `book_id > 0`（命中全表）+ `idx_loan_book` | ALL         | NULL                         | —       | 99960      | 100000   | 未测     |

> 耗时都取自 `EXPLAIN ANALYZE` 节点上的 `actual time=首行..末行`，只算引擎内部；客户端看到的 `N row in set (0.0xx sec)` 还要多一点网络往返。

## 实验一 · 无索引 → 有索引（等值条件）

**查什么**：`SELECT COUNT(*) FROM loan_big WHERE reader_id = 5;` 加索引前后各一次。

**优化前**（TREE 格式）：

```
-> Aggregate: count(0)  (cost=12371 rows=1)
    -> Filter: (loan_big.reader_id = 5)  (cost=10068 rows=9996)
        -> Table scan on loan_big  (cost=10068 rows=99960)
```

> 这一版「优化前」只跑了 `EXPLAIN`，**没跑 `EXPLAIN ANALYZE`，所以它的耗时是空的**（下表里也没填）。想补：「`DROP INDEX idx_loan_reader` 再跑一次，0.1 秒的事，加回来也一样快。

**优化后**：

```
mysql> ALTER TABLE loan_big ADD INDEX idx_loan_reader (reader_id);
Query OK, 0 rows affected (0.106 sec)

-> Aggregate: count(0)  (cost=7570 rows=1)  (actual time=5.01..5.01 rows=1 loops=1)
    -> Covering index lookup on loan_big using idx_loan_reader (reader_id = 5)
       (cost=2306 rows=22846)  (actual time=0.541..4.31 rows=12500 loops=1)
```

**前后对比**：

| 项             | 优化前                  | 优化后            |
|----------------|-------------------------|-------------------|
| `type`         | `ALL`                   | `ref`             |
| `key`          | `NULL`                  | `idx_loan_reader` |
| `Extra`        | `Using where`           | `Using index`     |
| `rows`（估算） | 9996                    | 22846             |
| 真实行数       | 12500                   | 12500             |
| 中间层         | `Filter` 逐行判 10 万次 | **整层消失**      |
| 总 cost        | 12371                   | 7570              |

**看出来什么**：

1. **`Filter` 那一层没了**——条件是「索引定位的边界」，不再是「扫完逐行判断」。这才是 `Using where` 消失的原因。
2. **`rows` 反而更不准了**：9996（低估 20%）→ 22846（高估 83%）。「有索引 `rows` 才可信」是错的。
3. **9996 是算出来的常数**：99960 × **10%**，即「无索引等值条件」的默认选择性，它压根没看数据。
4. **cost 只降 39%，但 `rows` 误差变大**，说明优化器比的是 cost 不是 rows——省掉的是 10 万次表页扫描（那 10068 的大头）。

**顺手验证「`ANALYZE` 能不能救回来」——不能**：

```
+----------+------------+-----------------+--------------+-------------+-----------+-------------+------------+
| Table    | Non_unique | Key_name        | Seq_in_index | Column_name | Collation | Cardinality | Index_type |
+----------+------------+-----------------+--------------+-------------+-----------+-------------+------------+
| loan_big |          1 | idx_loan_reader |            1 | reader_id   | A         |           7 | BTREE      |
+----------+------------+-----------------+--------------+-------------+-----------+-------------+------------+
```

↑ `Cardinality` 只有 **7**，真实是 8 个不同 `reader_id`。

```
+--------------+------------+-------------+
| stat_name    | stat_value | sample_size |
+--------------+------------+-------------+
| n_diff_pfx01 |          7 |           9 |
| n_leaf_pages |        108 |        NULL |
| size         |        161 |        NULL |
+--------------+------------+-------------+
```

↑ 只采了 **9 页**。

```
SELECT COUNT(DISTINCT reader_id) FROM loan_big;   -- 8
ANALYZE TABLE loan_big;                          -- status OK
EXPLAIN SELECT COUNT(*) FROM loan_big WHERE reader_id = 5;
-- 仍是 cost=7570 rows=22846，cost 只从 7576 掉到 7570，行数一点没变
```

所以：**统计里除了 `Cardinality`，其余几乎都不能当真；`ANALYZE` 也纠不回来，看真相只能 `SELECT COUNT(*)`**。

## 实验二 · 同一条 WHERE，取列不同 → 覆盖索引生效

**查什么**：`book` 表，同一个条件 `category = '科幻'`，一个要 `title`、一个只要主键。

```
EXPLAIN SELECT book_id, title FROM book WHERE category = '科幻';
EXPLAIN SELECT book_id FROM book WHERE category = '科幻';
```

```
+----+-------------+-------+------+-------------------+-------------------+---------+-------+------+----------+-------------+
| id | select_type | table | type | possible_keys     | key               | key_len | ref   | rows | filtered | Extra       |
+----+-------------+-------+------+-------------------+-------------------+---------+-------+------+----------+-------------+
|  1 | SIMPLE      | book  | ref  | idx_book_category | idx_book_category | 82      | const |    3 |   100.00 | NULL        |
|  1 | SIMPLE      | book  | ref  | idx_book_category | idx_book_category | 82      | const |    3 |   100.00 | Using index |
+----+-------------+-------+------+-------------------+-------------------+---------+-------+------+----------+-------------+
```

**看出来什么**：

1. 两条的 `type`、`key`、`key_len`、`rows` **完全一样**，区别只在 `Extra`：要 `title` 回表（`NULL`），只要 `book_id` 不回表（`Using index`）。
2. **`key_len = 82` 的来历**：`category VARCHAR(20)`，utf8mb4 一个字符最多 4 字节，20×4 = 80，`VARCHAR` 再拿 **2 字节**记长度 → **82**。
3. 二级索引的叶子天然带主键，所以「只查主键」不需要回表——这是覆盖索引最廉价的一种形态。

## 实验三 · 命中率放大到 62.5%，覆盖索引还撑得住

**查什么**：把条件从 `= 5` 改成 `<= 5`（命中 `reader_id` 1–5，占 62.5%），还是 `COUNT(*)`。

```
-> Aggregate: count(0)  (cost=21558 rows=1)  (actual time=22..22 rows=1 loops=1)
    -> Filter: (loan_big.reader_id <= 5)  (cost=10042 rows=49980)  (actual time=0.944..19.7 rows=62500 loops=1)
        -> Covering index range scan on loan_big using idx_loan_reader over (reader_id <= 5)
           (cost=10042 rows=49980)  (actual time=0.942..15.2 rows=62500 loops=1)
```

**前后对比（实验一 ref vs 这里 range）**：

| 项                  | `= 5`（12.5%）          | `<= 5`（62.5%）             |
|---------------------|-------------------------|-----------------------------|
| `type`              | `ref`                   | `range`                     |
| 节点名              | `Covering index lookup` | `Covering index range scan` |
| `rows`（估 / 真实） | 22846 / 12500           | 49980 / 62500               |
| 耗时                | 4.31 ms                 | 15.2 ms                     |

**看出来什么**：

1. **命中 62.5% 也没放弃索引**，因为 `Covering` 还在——**不用回表**。索引条目比表行窄得多，扫 62.5% 的窄索引仍然比扫 100% 的宽表便宜：cost 10042 < 全表 10068，**只赢 26**。
2. **这 26 的胜负是估出来的**：估算 49980、真实 62500，偏了 20%；按 `cost ÷ 估算行数` = 10042 ÷ 49980 ≈ **0.2/行** 折算，估准的话 cost ≈ 12500，直接超过 10068，大概就改判表扫了。
3. **中间 `Filter` 是多余的**：`range` 已经把范围限死，它还逐行复核了 62500 次，吃掉约 4.5 ms（19.7 − 15.2）。

## 实验四 · 同一个 `WHERE`，加 `SELECT *` → 立刻放弃索引

**查什么**：`WHERE` 一个字没改，只把 `COUNT(*)` 换成 `SELECT *`——多了「取全部列」这个要求。

```
-> Filter: (loan_big.reader_id <= 5)  (cost=10068 rows=49980)  (actual time=2.06..35.4 rows=62500 loops=1)
    -> Table scan on loan_big  (cost=10068 rows=99960)  (actual time=2.05..28.8 rows=100000 loops=1)
```

**前后对比（同一 `WHERE`，只改取列）**：

| 项      | 实验三 `COUNT(*)` | 实验四 `SELECT *` |
|---------|-------------------|-------------------|
| `type`  | `range`           | **`ALL`**         |
| `key`   | `idx_loan_reader` | `NULL`            |
| `Extra` | `Using index`     | `Using where`     |
| 耗时    | 15.2 ms           | 28.8 ms           |

**看出来什么**：

1. **「命中率高就放弃索引」有个前提：必须回表。** 要取的列不在索引里，62500 次随机回表才真正压过顺序扫一遍。
2. **`Filter` 在成本模型里不花钱**：`Filter (cost=10068)` 和 `Table scan (cost=10068)` 一模一样。筛 62500 行，cost 加 0。对比 `Aggregate 21558` vs 子节点 `10042`——聚合是要计费的。**这解释了 MySQL 为什么总低估「扫完再筛」**。
3. **`SET @@explain_format = TRADITIONAL` 对 `EXPLAIN ANALYZE` 无效**，它固定输出树。设置了没生效不是你的问题。
4. 别把这条的 28.8 ms 直接跟 `COUNT(*)` 的 15.2 ms 当成纯读写差距：`SELECT *` 还要把 62500 行造出来再扔掉（客户端总耗时 44 ms，比 35.4 ms 多出的约 8 ms 就在这）。

## 实验五 · 复合索引的列序之争（两种列序，都没被选中）

**查什么**：

```sql
SELECT * FROM loan_big
WHERE reader_id = 5 AND borrow_date > '2026-11-01' AND due_date = '2026-12-08';
```

先建 `idx_r_date (reader_id, borrow_date, due_date)`（范围列在中间）：

```
+----+-------------+----------+-------------+-----------------------------------------+------------------------------+---------+------+------+----------+------------------------------------------------------------+
| id | select_type | table    | type        | possible_keys                           | key                          | key_len | ref  | rows | filtered | Extra                                                      |
+----+-------------+----------+-------------+-----------------------------------------+------------------------------+---------+------+------+----------+------------------------------------------------------------+
|  1 | SIMPLE      | loan_big | index_merge | idx_loan_due,idx_loan_reader,idx_r_date | idx_loan_due,idx_loan_reader | 3,4     | NULL |   32 |    32.86 | Using intersect(idx_loan_due,idx_loan_reader); Using where |
+----+-------------+----------+-------------+-----------------------------------------+------------------------------+---------+------+------+----------+------------------------------------------------------------+
```

再建 `idx_r_date2 (reader_id, due_date, borrow_date)`（等值列在前）：

```
+----+-------------+----------+-------------+-----------------------------------------------------+------------------------------+---------+------+------+----------+------------------------------------------------------------+
| id | select_type | table    | type        | possible_keys                                       | key                          | key_len | ref  | rows | filtered | Extra                                                      |
+----+-------------+----------+-------------+-----------------------------------------------------+------------------------------+---------+------+------+----------+------------------------------------------------------------+
|  1 | SIMPLE      | loan_big | index_merge | idx_loan_due,idx_loan_reader,idx_r_date,idx_r_date2 | idx_loan_due,idx_loan_reader | 3,4     | NULL |   32 |    32.86 | Using intersect(idx_loan_due,idx_loan_reader); Using where |
+----+-------------+----------+-------------+-----------------------------------------------------+------------------------------+---------+------+------+----------+------------------------------------------------------------+
```

**看出来什么**：

1. **列序改对了，`key` 一个字没动**。`possible_keys` 从 3 个变 4 个——`idx_r_date2` 只是「有资格」，不等于被选中。
2. **为什么选 `index_merge`**：它估这条路 **32 行**；`idx_r_date2` 能走到的那一段只命中 **71 行**（下一小节实测，同一个前缀）。32 < 71，它选了 32。
3. **可 32 是错的**：真实结果就是 71，`rows=32` 低估一半，再乘 `filtered=32.86%` 变 **10.5 行**——**估 10.5、实 71，差近 7 倍，它就是拿这个数做的决定**。
4. **`key_len = 3,4` 是 `index_merge` 独有的**：`key` 里几个索引，`key_len` 就有几项，一一对应（`DATE` 3 / `INT` 4）。其余任何 `type` 都只有一项。

**再做一个减法：把范围条件摘掉，看它还选谁**

```sql
EXPLAIN SELECT * FROM loan_big WHERE reader_id = 5 AND due_date = '2026-12-08';
```

```
+----+-------------+----------+------+-----------------------------------------------------+-------------+---------+-------------+------+----------+-------+
| id | select_type | table    | type | possible_keys                                       | key         | key_len | ref         | rows | filtered | Extra |
+----+-------------+----------+------+-----------------------------------------------------+-------------+---------+-------------+------+----------+-------+
|  1 | SIMPLE      | loan_big | ref  | idx_loan_due,idx_loan_reader,idx_r_date,idx_r_date2 | idx_r_date2 | 7       | const,const |   71 |   100.00 | NULL  |
+----+-------------+----------+------+-----------------------------------------------------+-------------+---------+-------------+------+----------+-------+
```

**立刻变成 `ref` + `idx_r_date2`，`key_len = 7`（4 + 3），`rows = 71`，和真实行数分毫不差。** 同一张表、同一个索引，**只因为少了一个范围条件，计划就翻了**——这就是「范围列会截断后面的列」的现场版。

**顺带一个反例**：`rows = 71` 这次准得离谱，而实验一的 `22846` 高估 83%。同是估算，差别在**要不要外推**：单列 `reader_id = 5` 要命中一万多条、跨上百个索引页，引擎只读开头几页再外推；而 `(reader_id, due_date)` 这个前缀只命中 71 条，一两页数得清。

## 实验六 · `FORCE INDEX` 一压，证明它选错了

**查什么**：还是实验五那条三条件查询，逼它用 `idx_r_date2`。

```
EXPLAIN SELECT * FROM loan_big FORCE INDEX(idx_r_date2)
WHERE reader_id = 5 AND borrow_date > '2026-11-01' AND due_date = '2026-12-08';
```

```
+----+-------------+----------+-------+---------------+-------------+---------+------+------+----------+-----------------------+
| id | select_type | table    | type  | possible_keys | key         | key_len | ref  | rows | filtered | Extra                 |
+----+-------------+----------+-------+---------------+-------------+---------+------+------+----------+-----------------------+
|  1 | SIMPLE      | loan_big | range | idx_r_date2   | idx_r_date2 | 10      | NULL |    1 |   100.00 | Using index condition |
+----+-------------+----------+-------+---------------+-------------+---------+------+------+----------+-----------------------+
```

**`key_len = 10`（4 + 3 + 3），三列全参与定位。** 上一节「索引结构用不上第三列」的怀疑到此排除——**不是结构不行，是优化器没排它上场**。

**两条都真跑一遍**：

```
-- 优化器自己选的（index_merge），总 3.6 ms
-> Filter: ((loan_big.due_date = DATE'2026-12-08') and (loan_big.reader_id = 5) and (loan_big.borrow_date > DATE'2026-11-01'))
     (cost=25.5 rows=10.7)  (actual time=0.106..3.6 rows=71 loops=1)
    -> Intersect rows sorted by row ID  (cost=25.5 rows=32.5)  (actual time=0.103..3.58 rows=71 loops=1)
        -> Index range scan on loan_big using idx_loan_due over (due_date = '2026-12-08')
           (cost=0.00209..0.297 rows=142)  (actual time=0.0518..0.0974 rows=142 loops=1)
        -> Index range scan on loan_big using idx_loan_reader over (reader_id = 5)
           (cost=618e-6..14.1 rows=22846)  (actual time=0.014..2.86 rows=12425 loops=1)

-- FORCE INDEX 逼出来的，总 0.252 ms
-> Index range scan on loan_big using idx_r_date2
   over (reader_id = 5 AND due_date = '2026-12-08' AND '2026-11-01' < borrow_date),
   with index condition: ((loan_big.due_date = DATE'2026-12-08') and (loan_big.reader_id = 5) and (loan_big.borrow_date > DATE'2026-11-01'))
   (cost=0.71 rows=1)  (actual time=0.0361..0.252 rows=71 loops=1)
```

**前后对比**：

| 项          | `index_merge`（优化器自己选）        | `idx_r_date2`（FORCE INDEX） |
|-------------|--------------------------------------|------------------------------|
| 时间花在哪  | 扫 142 条 + 扫 12425 条，再排序求交  | 一次定位到 71 条             |
| 最贵的节点  | `idx_loan_reader` 那一路 **2.86 ms** | ——                           |
| 实测总耗时  | **3.6 ms**                           | **0.252 ms**                 |
| 估算 `rows` | 32.5                                 | 1                            |

**快 14 倍。这不是推测，是量出来的。**

**几个必须记住的细节**：

1. **`Using index condition`**（ICP）：三个条件在索引页上判完，不合格的行根本不回表。
2. **`actual rows=12425` 比 `COUNT(*)` 的 12500 少 75**——最可能是求交「一路读空就停」：`idx_loan_due` 只有 142 条，它的最大 row ID 一到，`reader_id` 那边剩下的行不可能再匹配，扫描就地收工。（推断，不影响结论。）
3. **FORCE 下 `cost=0.71`，而它选的是 `25.5`**——**它明明能算出 0.71 却选了 25.5**，说明这条路没按 0.71 进候选。是压根没进、还是进候选时用了另一套估价，只有 `EXPLAIN FORMAT=JSON` 的 `considered_access_paths` 能回答，这里留个问号。
4. **`rows=1` 低估 70 倍，计划却是对的**。这是本组唯一一次往低处错，也是第四次证明：`rows` 不可靠，方向也不固定。

## 实验七 · 函数套在索引列上：不是估错，是没得选

**查什么**：`borrow_date` 上已经有 `idx_loan_borrow`，同一批数据，只换 `WHERE` 的写法。

```sql
-- 写法 A：对索引列套函数
SELECT * FROM loan_big WHERE YEAR(borrow_date) = 2025 AND MONTH(borrow_date) = 11;

-- 写法 B：把运算挪到常量那边
SELECT * FROM loan_big WHERE borrow_date >= '2025-11-01' AND borrow_date < '2025-12-01';
```

**写法 A 的计划**：

```
+----+-------------+----------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table    | partitions | type | possible_keys | key  | key_len | ref  |  rows | filtered | Extra       |
+----+-------------+----------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | SIMPLE      | loan_big | NULL       | ALL  | NULL          | NULL |    NULL | NULL | 99960 |   100.00 | Using where |
+----+-------------+----------+------------+------+---------------+------+---------+------+-------+----------+-------------+
```

**写法 B 的计划**：

```
+----+-------------+----------+------------+-------+-----------------+-----------------+---------+------+------+----------+-----------------------+
| id | select_type | table    | partitions | type  | possible_keys   | key             | key_len | ref  | rows | filtered | Extra                 |
+----+-------------+----------+------------+-------+-----------------+-----------------+---------+------+------+----------+-----------------------+
|  1 | SIMPLE      | loan_big | NULL       | range | idx_loan_borrow | idx_loan_borrow |       3 | NULL | 4290 |   100.00 | Using index condition |
+----+-------------+----------+------------+-------+-----------------+-----------------+---------+------+------+----------+-----------------------+
```

**前后对比**：

| 项                  | 写法 A（函数）      | 写法 B（范围）          |
|---------------------|---------------------|-------------------------|
| `type`              | **`ALL`**           | `range`                 |
| `possible_keys`     | **`NULL`**          | `idx_loan_borrow`       |
| `key`               | `NULL`              | `idx_loan_borrow`       |
| `key_len`           | `NULL`              | `3`                     |
| `rows`（估 / 真实） | 99960 / 100000      | 4290 / **4290**         |
| `Extra`             | `Using where`       | `Using index condition` |
| 中间层              | `Filter` 逐行算函数 | **没有 `Filter`**       |
| 实测耗时            | **35.9 ms**         | **4.65 ms**             |

**两条都真跑一遍**：

```
-- 写法 A，35.9 ms
-> Filter: ((year(loan_big.borrow_date) = 2025) and (month(loan_big.borrow_date) = 11))
   (cost=10068 rows=99960)  (actual time=1.21..35.9 rows=4290 loops=1)
    -> Table scan on loan_big  (cost=10068 rows=99960)  (actual time=1.16..29.3 rows=100000 loops=1)

-- 写法 B，4.65 ms
-> Index range scan on loan_big using idx_loan_borrow
   over ('2025-11-01' <= borrow_date < '2025-12-01'),
   with index condition: ((loan_big.borrow_date >= DATE'2025-11-01') and (loan_big.borrow_date < DATE'2025-12-01'))
   (cost=1931 rows=4290)  (actual time=0.629..4.65 rows=4290 loops=1)
```

**看出来什么**：

1. **`possible_keys` 是 `NULL`，不是「有资格但没选」。** 实验五那两条会看到 `possible_keys` 列了三个四个索引、`key` 只有其中两个——那是「算过了，太贵，不用」。这里是**表达式在索引里根本不存在，连候选都进不去**。同样一个 `key = NULL`，成因完全不同，别混成一句「优化器没选」。
2. **优化器没估错，这是本组唯一一次。** `rows = 99960` 对真实 10 万行只偏 **0.04%**，估得相当准——可它只能全表扫，因为**没有第二条路可选**。实验五那种「估 10.5、实 71，差 7 倍」是估错选错；这里是估对了也没得选。**两种病，两种药。**
3. **6.6 ms 花在算函数上。** `Table scan` 自己只占 29.3 ms，上面那层 `Filter` 把它拖到 35.9 ms。写法 B 连 `Filter` 层都没有——条件跟着索引页一起判完（`with index condition`）。
4. **`rows = 4290` 精确。** 这是第五个估算样本，第二次分毫不差（另一次是实验五的 71）。两次的共同点：**命中行数少、跨的索引页少，能数清，不必外推**；而 22846 那次要跨上百个索引页，只能读开头几页估。
5. **7.7 倍，不是 23 倍。** 扫描量差 23 倍（100000 / 4290），耗时只差 7.7 倍——写法 B 还要回表取 `SELECT *` 的全部列，4290 次随机回表吃掉了一部分便宜。

**第三条路：函数索引（MySQL 8.0.13+）**

```sql
-- 括号套两层，少一层就变成普通列索引
ALTER TABLE loan_big ADD INDEX idx_borrow_ym ((YEAR(borrow_date)), (MONTH(borrow_date)));
```

原来那句一个字不用改：

```
+----+-------------+----------+------------+------+---------------+---------------+---------+-------------+------+----------+-------+
| id | select_type | table    | partitions | type | possible_keys | key           | key_len | ref         | rows | filtered | Extra |
+----+-------------+----------+------------+------+---------------+---------------+---------+-------------+------+----------+-------+
|  1 | SIMPLE      | loan_big | NULL       | ref  | idx_borrow_ym | idx_borrow_ym |       7 | const,const | 4290 |   100.00 | NULL  |
+----+-------------+----------+------------+------+---------------+---------------+---------+-------------+------+----------+-------+
```

`type` 变 `ref`，`ref = const,const`，`rows = 4290` 精确，`Extra = NULL`——条件全在索引上解完（没有 `Using where`），但 `SELECT *` 要回表（没有 `Using index`）。

**代价三条，别当首选**：

- **表达式必须逐字匹配**：`EXTRACT(YEAR FROM borrow_date)` 不认，`MONTH(borrow_date) = 11` 单独写也不认。优化器比的是表达式文本，不是数学等价。
- **救的是这一句，不是这一类**：换成 `borrow_date BETWEEN '2025-11-01' AND '2025-12-01'`（业务里更常见的形态）又回全表扫。
- **多一棵索引 = 多一份写入开销和磁盘**。

> `key_len = 7` 说明两列都进了定位（跟 `ref = const,const` 对得上）。**但 7 具体怎么拆给年、月，我没查证**——函数索引在 InnoDB 里物化成隐藏生成列，各占几字节要看 `SHOW CREATE TABLE loan_big` 里那两列的真实类型。**别顺手记成 4+3**，那是 `idx_r_date2`（INT + DATE）的拆法，跟这里不是一回事。

## 实验八 · 命中率过高：`possible_keys` 有值，`key` 却是 NULL

**目的**：验证「索引在、条件也在，但优化器算完成本主动放弃」——六种失效情况里唯一一种**优化器决策正确**的。

**步骤**（先删再建，否则报 `ERROR 1061 (42000): Duplicate key name 'idx_loan_book'`）：

```sql
ALTER TABLE loan_big DROP INDEX idx_loan_book;
ALTER TABLE loan_big ADD INDEX idx_loan_book (book_id);
ANALYZE TABLE loan_big;
EXPLAIN SELECT * FROM loan_big WHERE book_id > 0;
```

**实测（Mac / bookloop / 10 万行）**：

```
+----+-------------+----------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table    | partitions | type | possible_keys | key  | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+----------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | SIMPLE      | loan_big | NULL       | ALL  | idx_loan_book | NULL | NULL    | NULL | 99960 |    50.00 | Using where |
+----+-------------+----------+------------+------+---------------+------+---------+------+-------+----------+-------------+
1 row in set, 1 warning (0.001 sec)
```

**逐列读**：

| 列              | 值              | 意思                                      |
|-----------------|-----------------|-------------------------------------------|
| `possible_keys` | `idx_loan_book` | **索引进了候选**——这一步和实验七完全不同  |
| `key`           | `NULL`          | 候选归候选，最后没选它                    |
| `rows`          | `99960`         | 预计扫全表                                |
| `filtered`      | `50.00`         | **套的常数，不是真实命中率**（真实 100%） |
| `Extra`         | `Using where`   | 扫完在 Server 层过滤                      |

**两个数字都不能信**：

1. **`filtered = 50.00`**：`book_id > 0` 事实上 100% 命中，优化器却写 50。范围条件在没有统计/直方图时默认给 50%，**它不知道 `book_id` 的下界在哪里**。所以 `filtered` 不能拿来判断条件筛得狠不狠。
2. **`rows = 99960`**：真实 100000，差 40。这是 InnoDB 统计表里的 `n_rows`（采样估算值），**不是 `COUNT(*)`**。同一张表上 `99960` 已经出现三次（实验七的 EXPLAIN、`EXPLAIN ANALYZE` 树的 `Table scan`、这里），同源。实测坐实：

```sql
SELECT n_rows FROM mysql.innodb_table_stats WHERE table_name = 'loan_big';
```

```text
+--------+
| n_rows |
+--------+
|  99960 |
+--------+
1 row in set (0.002 sec)
```

一模一样。**优化器全表扫时的 `rows` 就是抄统计表的 `n_rows`，不会真去数一遍**——`EXPLAIN` 从不执行查询，只读统计。所以 `rows` 只能当量级看；`ANALYZE TABLE` 刷的也正是这张表（`innodb_table_stats` 由它更新）。

**和实验七摆在一起看**：

| 场景              | `possible_keys`   | `key` | 成因                                 | 药方                                  |
|-------------------|-------------------|-------|--------------------------------------|---------------------------------------|
| 实验七 · 函数套列 | **NULL**          | NULL  | 表达式在索引里根本不存在，**没得选** | 改写法 → 范围条件；改不动再建函数索引 |
| 实验八 · 命中全表 | **idx_loan_book** | NULL  | 进了候选，**成本算下来淘汰**         | 改条件的选择性；改不了就认表扫        |

**一句话**：`possible_keys` 就是那条分界线——**有值 = 选过但放弃；NULL = 根本没得选。** 两种 `type = ALL` 长一个样，药方相反。

**要不要优化**：不用。`book_id > 0` 这种「命中全表」的条件在业务里本身没意义，真正的修法是**检查业务是否真需要捞这么多行**（分页、加更严的条件），而不是逼优化器走索引。

## 实验九 · `LIKE` 前缀能不能走索引（§6 ③）

**前置**：`ALTER TABLE book ADD INDEX idx_book_title (title);` -> `SHOW INDEX` 从 4 行变 5 行，`Sub_part = NULL`（整列索引）、`Cardinality = 12`。

**一个环境坑**：本机 `SELECT @@explain_format;` = `TREE`，`EXPLAIN` 直接出树，不是 12 列网格。要 12 列得写 `EXPLAIN FORMAT=TRADITIONAL`，或 `SET SESSION explain_format = 'TRADITIONAL';`（这条 `SET` 只影响当前会话）。

```
EXPLAIN ... title LIKE '三体%'
  -> Index range scan on book using idx_book_title
     over ('三体' <= title <= '三体????…')          cost=1.61  rows=3

EXPLAIN ... title LIKE '%简史%'
  -> Filter: (book.title like '%简史%')             cost=1.45  rows=1.33
       -> Table scan on book                        cost=1.45  rows=12

EXPLAIN FORMAT=TRADITIONAL ... title LIKE '%简史%'
  type=ALL / possible_keys=NULL / key=NULL / rows=12 / filtered=11.11 / Using where
```

**三条结论**：

1. 那串 `?` 不是乱码，是**范围的上界**——`LIKE '三体%'` 被改写成了 `title >= '三体' AND title <= '三体<一串最大字符>'`。**前缀能走索引的机制就在这里**：两端都确定，能定位起点往后扫。
2. `filtered = 11.11` 和树形里的 `rows = 1.33` 是同一个数：`12 x 11.11% = 1.33`。**11.11% 是 MySQL 对前置通配 `LIKE` 硬编码的常数（1/9），不是统计值**；真实命中 2 行，估 1.33。
3. `possible_keys = NULL` —— 这条属于「**根本没得选**」，不是「选过又放弃」。与实验八（`possible_keys` 有值、`key` 为 NULL）是两种病。

**`SHOW WARNINGS` 这次帮不上忙**：只有 `Note 1003`，内容是原样语句，`LIKE '%简史%'` 一个字都没改。对比实验六那次的 `Warning 1739`（直接说「因类型转换，这个索引用不了」）——**`1003` 反映语法改写，不反映优化器决策，不能当判据**。

**代价反直觉**：走索引 `cost=1.61`，全表扫 `cost=1.45`。12 行在同一页里，走索引要「查索引 -> 回表」来回三趟。**这张表只能证明「走不走索引」，证明不了「快多少」。**

## 实验十 · 元数据锁：`ALTER` 为什么能卡十分钟

**场景**：终端 A `START TRANSACTION; SELECT * FROM book WHERE book_id = 2;`（只读、不提交）；终端 C `ALTER TABLE book ADD INDEX idx_book_title (title);` -> **没有任何输出，一直卡着**。按 `^C` 得到 `ERROR 1317 Query execution was interrupted`（自己中断的，不是数据库失败）。

**为什么不报 1205**：

| 等的是什么                           | 超时参数                   | 默认值                |
|--------------------------------------|----------------------------|-----------------------|
| 行锁（`UPDATE` 撞 `UPDATE`）         | `innodb_lock_wait_timeout` | 50 秒 -> `ERROR 1205` |
| 元数据锁 MDL（`ALTER` 撞未提交事务） | `lock_wait_timeout`        | 31536000 秒（365 天） |

**三张表，缺一不可**：

| 想知道                     | 查哪里                              | 看哪个字段                                                  |
|----------------------------|-------------------------------------|-------------------------------------------------------------|
| 有没有人在等               | `SHOW PROCESSLIST`                  | `State = Waiting for table metadata lock`                   |
| 谁开着事务、多久、改了几行 | `information_schema.innodb_trx`     | `trx_mysql_thread_id` / `trx_started` / `trx_rows_modified` |
| 谁握着哪把锁、谁在排队     | `performance_schema.metadata_locks` | `LOCK_TYPE` / `LOCK_STATUS`                                 |
| 我自己是哪个连接           | `SELECT CONNECTION_ID();`           | 查之前先做这一步                                            |

**实测读数**：

- `SHOW PROCESSLIST` 里 `Id 73` 是 `Sleep`、`Time = 73`、`Info = NULL`，看起来最可疑——**它不是元凶**。
- `innodb_trx` 给出 `trx_mysql_thread_id = 74`、`secs = 578`、`trx_rows_modified = 1`。**578 和 `PROCESSLIST` 里任何 `Time` 都对不上**——`Time` 是「连接空闲多久」，不是「事务开了多久」，拿它判长事务一定错。
- `metadata_locks` 三行：`74 SHARED_WRITE GRANTED` / `77 SHARED_UPGRADABLE GRANTED` / `77 EXCLUSIVE PENDING`。**`ALTER` 分两步取锁**，第一步拿到、第二步卡住。
- 两行 `77` 的 `PROCESSLIST_STATE` 完全一样——**那是会话级字段，不是锁级**，只能看 `LOCK_STATUS`。

**解开**：在持锁连接里 `ROLLBACK;`，`ALTER` 立刻完成，`SHOW INDEX` 从 4 行变 5 行。急救用 `KILL <id>`（断连接、回滚事务）；`KILL QUERY <id>` 只终止语句，**不解锁**。

## 附一 · `Cardinality` 到底是什么（第 7 题）

```
+----------+------------+-----------------+--------------+-------------+-----------+-------------+------------+
| Table    | Non_unique | Key_name        | Seq_in_index | Column_name | Collation | Cardinality | Index_type |
+----------+------------+-----------------+--------------+-------------+-----------+-------------+------------+
| loan_big |          1 | idx_loan_reader |            1 | reader_id   | A         |           7 | BTREE      |
+----------+------------+-----------------+--------------+-------------+-----------+-------------+------------+
```

↑ 注意 `Cardinality = 7`。

`Cardinality` 是「这一列大约有多少个**不同值**」——优化器拿它估「一个等值条件能命中多大比例」。它是**采样估算**，不是精确统计：`loan_big` 有 8 个不同的 `reader_id`，它采了 **9 页**，只数出 **7** 个。所以 `Cardinality` 只配用来「判断该不该建索引」（值越接近行数越值得建唯一索引），不能当真实去重数。

精确值只有一条路：`SELECT COUNT(DISTINCT reader_id) FROM loan_big;` → **8**。

## 附二 · 其余题目

- [x] **第 4 题 隐式类型转换（已完成）**

  **表结构**（Mac / bookloop）：`phone varchar(20) NOT NULL`、`UNIQUE KEY uk_reader_phone (phone)`、`Cardinality = 12`。`reader` 共 12 行（`AUTO_INCREMENT = 13`）。

  **结果层面看不出任何差别**：两条 `SELECT` 输出逐字相同，都是 `1 row in set (0.001 sec)`。

  **计划层面天差地别**：

  ```
  A. phone = 13800001111（传数字）
+----+-------------+--------+------------+------+-----------------+------+---------+------+------+----------+-------------+
| id | select_type | table  | partitions | type | possible_keys   | key  | key_len | ref  | rows | filtered | Extra       |
+----+-------------+--------+------------+------+-----------------+------+---------+------+------+----------+-------------+
|  1 | SIMPLE      | reader | NULL       | ALL  | uk_reader_phone | NULL | NULL    | NULL |   12 |    10.00 | Using where |
+----+-------------+--------+------------+------+-----------------+------+---------+------+------+----------+-------------+
  1 row in set, 3 warnings (0.000 sec)
  ```

  ```
  SHOW WARNINGS;
+---------+------+---------------------------------------------------------------------------------------------------------+
| Level   | Code | Message                                                                                                 |
+---------+------+---------------------------------------------------------------------------------------------------------+
| Warning | 1739 | Cannot use ref access on index 'uk_reader_phone' due to type or collation conversion on field 'phone'   |
| Warning | 1739 | Cannot use range access on index 'uk_reader_phone' due to type or collation conversion on field 'phone' |
+---------+------+---------------------------------------------------------------------------------------------------------+
  3 rows in set (0.000 sec)
  ```

  ```
  C. FORCE INDEX (uk_reader_phone) + phone = '13800001111'（传字符串）
+----+-------------+--------+------------+-------+-----------------+-----------------+---------+-------+------+----------+-------+
| id | select_type | table  | partitions | type  | possible_keys   | key             | key_len | ref   | rows | filtered | Extra |
+----+-------------+--------+------------+-------+-----------------+-----------------+---------+-------+------+----------+-------+
|  1 | SIMPLE      | reader | NULL       | const | uk_reader_phone | uk_reader_phone | 82      | const |    1 |   100.00 | NULL  |
+----+-------------+--------+------------+-------+-----------------+-----------------+---------+-------+------+----------+-------+
  1 row in set, 1 warning (0.000 sec)
  ```

  **B 组（传数字 + `FORCE INDEX`）与 A 逐字相同**：`type=ALL`、`key=NULL`、`rows=12`、`Using where`，一个字没变——**强制也救不回来**。

  **读数**：

| 项         | 传数字                   | 传字符串          |
|------------|--------------------------|-------------------|
| `type`     | `ALL`                    | **`const`**       |
| `key`      | `NULL`                   | `uk_reader_phone` |
| `key_len`  | `NULL`                   | **`82`**          |
| `rows`     | 12                       | 1                 |
| `filtered` | 10.00                    | 100.00            |
| warnings   | **3**（2 × 1739 + 1003） | 1（1003）         |

  **五条结论**：

  1. **`Warning 1739` 是官方证词**：`Cannot use ref access / range access on index 'uk_reader_phone' due to type or collation conversion on field 'phone'`。优化器**直接点名**说转换导致索引不可用，不需要靠 `type` 反推。
  2. **`key_len = 82` 实测印证** `20 × 4 + 2`（utf8mb4），与第 3 节 `title` 的 82 同源（`title` 也是 `VARCHAR(20)`）。
  3. **`type = const` 是阶梯顶端**：唯一索引 + 常量等值，优化器执行前就知道最多一行，直接当常量处理。`ref=const`、`rows=1`、`filtered=100.00` 三处一致。
  4. **`Note 1003` 不能当判据**：它显示的是原样条件，`phone` 直接和数字比，**没有任何 `cast`**——转换发生在执行期比较时，不在 SQL 改写阶段。**唯一可靠判据是 warnings 里有没有 1739。**
  5. **`filtered` 又全是常数**：等值 10.00（12 行表真实 8.33%）、const 情形 100.00（唯一索引确定一行）、范围 50.00（实验八）。**三个值没有一个是按数据分布算的。**

- [x] **第 5、6 题 MVCC 与锁（过程见 `day32-practice.md` 第 5、6 题，结论如下）**

  两件都实测过了，这里只留结论，过程见 practice：

  - **MVCC 分两层**：A 未提交时 B 任何情况都看不到（undo log + 版本链）；A 提交后 B 看不看得见，取决于 B 在不在事务里——不开事务会立刻看到新值，开了事务则保持旧值直到自己 `COMMIT`。
  - **锁的范围由「怎么找行」决定**：`WHERE author = '刘慈欣'`（无索引）锁住 `PRIMARY` 上 **13** 条（12 行 + supremum），`LOCK_MODE = X`；`WHERE book_id = 2`（唯一索引等值）只有 **1** 条，`LOCK_MODE = X,REC_NOT_GAP`。前者让另一个终端改无关行也 `ERROR 1205`，后者 0.000 秒返回。

---

*本记录里的计划、行数、耗时都来自 2026-12-05 在 `bookloop` 库上的实跑输出，`EXPLAIN ANALYZE` 的树只重排了换行缩进，数字一个没改。*  
*`rows` / `cost` 是 MySQL 自己给的**估算**，不是结果；标「未测」的两处确实没测——留空比编一个数有用。锁与 MVCC 两题已在 12-05 晚补跑，结论见上。*
