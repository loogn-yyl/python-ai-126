1. 造 loan_big 10 万行，记录「无索引 / 有索引」两次查询的 type、rows、Extra 和耗时，做成一张对比表。
- 造 loan_big 10 万行：
```
USE bookloop;

-- LIKE 只复制表结构和索引，不复制外键（这正是我们要的）
CREATE TABLE loan_big LIKE loan;
ALTER TABLE loan_big DROP INDEX idx_loan_reader;   -- 先删掉，一会儿对比用

-- 关掉递归深度限制（这个设置只影响当前会话）
SET SESSION cte_max_recursion_depth = 200000;

INSERT INTO loan_big (book_id, reader_id, borrow_date, due_date, return_date)
WITH RECURSIVE seq AS (
  SELECT 1 AS n
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 100000
)
SELECT
  (n % 12) + 1,
  (n % 8)  + 1,
  DATE_ADD('2025-01-01', INTERVAL n % 700 DAY),
  DATE_ADD('2025-01-15', INTERVAL n % 700 DAY),
  CASE WHEN n % 3 = 0 THEN DATE_ADD('2025-01-10', INTERVAL n % 700 DAY) ELSE NULL END
FROM seq;
```
```
Query OK, 100000 rows affected (0.448 sec)
Records: 100000  Duplicates: 0  Warnings: 0
```

- 无索引：
`EXPLAIN SELECT COUNT(*) FROM loan_big WHERE reader_id = 5;`
```
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                                                                 |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| -> Aggregate: count(0)  (cost=12371 rows=1)
    -> Filter: (loan_big.reader_id = 5)  (cost=10068 rows=9996)
        -> Table scan on loan_big  (cost=10068 rows=99960)
 |
+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)
```
`SELECT COUNT(*) FROM loan_big WHERE reader_id = 5;`
```
+----------+
| COUNT(*) |
+----------+
|    12500 |
+----------+
1 row in set (0.028 sec)
```

- 有索引：
`ALTER TABLE loan_big ADD INDEX idx_loan_reader (reader_id);`
```
Query OK, 0 rows affected (0.106 sec)
Records: 0  Duplicates: 0  Warnings: 0
```
`EXPLAIN SELECT COUNT(*) FROM loan_big WHERE reader_id = 5;`
```
+----------------------------------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                                            |
+----------------------------------------------------------------------------------------------------------------------------------------------------+
| -> Aggregate: count(0)  (cost=7576 rows=1)
    -> Covering index lookup on loan_big using idx_loan_reader (reader_id = 5)  (cost=2312 rows=22846)
 |
+----------------------------------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)
```
`SELECT COUNT(*) FROM loan_big WHERE reader_id = 5;`
```
+----------+
| COUNT(*) |
+----------+
|    12500 |
+----------+
1 row in set (0.004 sec)
```

- 对比表（按 FORMAT=TRADITIONAL 的口径填；屏幕上那份是树形，Table scan 对应 type=ALL，Covering index lookup 对应 type=ref）：
| 项 | 无索引 | 有索引 |
| --- | --- | --- |
| type | ALL（全表扫）| ref（等值定位） |
| possible_keys | NULL | idx_loan_reader |
| key | NULL | idx_loan_reader |
| key_len | NULL | 4（int 4 字节） |
| rows（估算）| 99960 | 22846 |
| Extra | Using where | Using index |
| 真实行数 | 12500 | 12500 |
| 耗时 | 0.028 sec | 0.004 sec |
rows 从 99960 掉到 22846，耗时 0.028 → 0.004（7 倍）。但两个 rows 都不是真数：99960 是统计表里的采样值（真实 100000，差 40），22846 是估算（真实 12500，高 83%）。

2. 给 book 表建复合索引 (category, price)，然后用 5 条不同的 WHERE 组合去 EXPLAIN，判断哪些用上了索引、哪些没用。
```
ALTER TABLE book ADD INDEX idx_b_category_price (category, price);

EXPLAIN SELECT * FROM book WHERE category = '科幻';
EXPLAIN SELECT * FROM book WHERE category = '历史' AND price = 68.00;
EXPLAIN SELECT * FROM book WHERE category = '科幻' AND price > 30;
EXPLAIN SELECT * FROM book WHERE price > 30;
EXPLAIN SELECT * FROM book WHERE category IN ('科幻', '历史') AND price = 23.00;
```
```
Query OK, 0 rows affected (0.035 sec)
Records: 0  Duplicates: 0  Warnings: 0

+-------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                   |
+-------------------------------------------------------------------------------------------+
| -> Index lookup on book using idx_book_category (category = '科幻')  (cost=0.8 rows=3)
   |
+-------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)

+------------------------------------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                                              |
+------------------------------------------------------------------------------------------------------------------------------------------------------+
| -> Filter: (book.price = 68.00)  (cost=0.52 rows=0.2)
    -> Index lookup on book using idx_book_category (category = '历史')  (cost=0.52 rows=2)
   |
+------------------------------------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.000 sec)

+--------------------------------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                                          |
+--------------------------------------------------------------------------------------------------------------------------------------------------+
| -> Filter: (book.price > 30.00)  (cost=0.6 rows=1)
    -> Index lookup on book using idx_book_category (category = '科幻')  (cost=0.6 rows=3)
   |
+--------------------------------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.000 sec)

+-----------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                             |
+-----------------------------------------------------------------------------------------------------+
| -> Filter: (book.price > 30.00)  (cost=1.45 rows=4)
    -> Table scan on book  (cost=1.45 rows=12)
 |
+-----------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.000 sec)

+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                                                                                                                                                      |
+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| -> Index range scan on book using idx_b_category_price over (category = '历史' AND price = 23.00) OR (category = '科幻' AND price = 23.00), with index condition: ((book.price = 23.00) and (book.category in ('科幻','历史')))  (cost=1.41 rows=2)
         |
+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)
```
判断（只有第 ⑤ 条真用上了复合索引）：
| # | WHERE | 走的是哪个索引 | 复合索引用了几列 |
| --- | --- | --- | --- |
| ① | category = '科幻' | idx_book_category（单列）| 0 |
| ② | category = '历史' AND price = 68.00 | idx_book_category + Filter | 0 |
| ③ | category = '科幻' AND price > 30 | idx_book_category + Filter | 0 |
| ④ | price > 30 | 无，全表扫 | — |
| ⑤ | category IN ('科幻','历史') AND price = 23.00 | idx_b_category_price | 2 |

3. 把 WHERE YEAR(borrow_date) = 2025 AND MONTH(borrow_date) = 11 改成范围写法 borrow_date >= '2025-11-01' AND borrow_date < '2025-12-01'，用 EXPLAIN 前后对比，记录 type 的变化。（改成整年 2025 也行，但那一整年占了一半数据，优化器可能干脆不用索引——对比就不干净了。）
- 注：loan_big 上已经有函数索引 idx_borrow_ym，所以函数版走的是它、不是全表扫。想复现「函数套列 → 索引失效」，得先执行 DROP INDEX idx_borrow_ym ON loan_big; 再 EXPLAIN（教材 §6① 的 type=ALL 就是那个状态）。

- 改前：
```
EXPLAIN SELECT * FROM loan_big
WHERE YEAR(borrow_date) = 2025 AND MONTH(borrow_date) = 11;
```
```
+----------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                    |
+----------------------------------------------------------------------------------------------------------------------------+
| -> Index lookup on loan_big using idx_borrow_ym (year(borrow_date) = 2025, month(borrow_date) = 11)  (cost=646 rows=4290)
 |
+----------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)
```

- 改后：
```
EXPLAIN SELECT * FROM loan_big
WHERE borrow_date >= '2025-11-01' AND borrow_date < '2025-12-01';
```
```
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                                                                                                                                                           |
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| -> Index range scan on loan_big using idx_loan_borrow over ('2025-11-01' <= borrow_date < '2025-12-01'), with index condition: ((loan_big.borrow_date >= DATE'2025-11-01') and (loan_big.borrow_date < DATE'2025-12-01'))  (cost=1931 rows=4290)
 |
+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)
```

4. 造一个「隐式类型转换」的例子：WHERE phone = 13800001111 和 WHERE phone = '13800001111'，对比 EXPLAIN。
- 传数字：
```
EXPLAIN SELECT * FROM reader WHERE phone = 13800001111;
SHOW WARNINGS;
```
```
+-----------------------------------------------------------------------------------------------------------------+
| EXPLAIN                                                                                                         |
+-----------------------------------------------------------------------------------------------------------------+
| -> Filter: (reader.phone = 13800001111)  (cost=1.45 rows=1.2)
    -> Table scan on reader  (cost=1.45 rows=12)
 |
+-----------------------------------------------------------------------------------------------------------------+
1 row in set, 3 warnings (0.001 sec)

+---------+------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Level   | Code | Message                                                                                                                                                                                                                                                                                                           |
+---------+------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Warning | 1739 | Cannot use ref access on index 'uk_reader_phone' due to type or collation conversion on field 'phone'                                                                                                                                                                                                             |
| Warning | 1739 | Cannot use range access on index 'uk_reader_phone' due to type or collation conversion on field 'phone'                                                                                                                                                                                                           |
| Note    | 1003 | /* select#1 */ select `bookloop`.`reader`.`reader_id` AS `reader_id`,`bookloop`.`reader`.`name` AS `name`,`bookloop`.`reader`.`phone` AS `phone`,`bookloop`.`reader`.`reg_date` AS `reg_date`,`bookloop`.`reader`.`status` AS `status` from `bookloop`.`reader` where (`bookloop`.`reader`.`phone` = 13800001111) |
+---------+------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
3 rows in set (0.000 sec)
```

- 传字符串：
```
EXPLAIN SELECT * FROM reader WHERE phone = '13800001111';
```
```
+-------------------------------------------------------+
| EXPLAIN                                               |
+-------------------------------------------------------+
| -> Rows fetched before execution  (cost=0..0 rows=1)
 |
+-------------------------------------------------------+
1 row in set, 1 warning (0.001 sec)
```

5. 开两个终端，做一次「A 改不提交、B 查看不到」的 MVCC 实验，把两边每一步的输出抄下来。
```
SELECT @@transaction_isolation;   -- REPEATABLE-READ
SELECT @@autocommit;              -- 1
SELECT price FROM book WHERE book_id = 2;   -- 23.00（基线）

-- ① 终端 A：改价，不提交
START TRANSACTION;
UPDATE book SET price = 999.00 WHERE book_id = 2;

-- ② 终端 B：直接查
SELECT price FROM book WHERE book_id = 2;

-- ③ 终端 A：提交
COMMIT;

-- ④ 终端 B：再查
SELECT price FROM book WHERE book_id = 2;
```
终端 B 的两次查询：
```
mysql> SELECT price FROM book WHERE book_id = 2;
+-------+
| price |
+-------+
| 23.00 |
+-------+
1 row in set (0.000 sec)

mysql> SELECT price FROM book WHERE book_id = 2;
+--------+
| price  |
+--------+
| 999.00 |
+--------+
1 row in set (0.000 sec)
```

6. 在终端 A 里执行一条不带索引条件的 UPDATE 不提交，然后到终端 B 里更新主键不同的另一行，观察 B 是否被阻塞。这说明什么？
- 先确认有没有索引 `SHOW INDEX FROM book;`，结果只有 4 个索引：PRIMARY(book_id)、uk_book_isbn(isbn)、idx_book_pub(pub_id)、idx_book_category(category)。

- 终端 A
```
START TRANSACTION;
UPDATE book SET price = 100 WHERE author = '刘慈欣';
```
```
Query OK, 0 rows affected (0.000 sec)

Query OK, 1 row affected (0.001 sec)
Rows matched: 3  Changed: 1  Warnings: 0
```

- 终端 B：看它到底锁了什么
```
SELECT INDEX_NAME, LOCK_MODE, COUNT(*) AS locks
FROM performance_schema.data_locks
WHERE OBJECT_NAME = 'book'
GROUP BY INDEX_NAME, LOCK_MODE;
```
```
+------------+-----------+-------+
| INDEX_NAME | LOCK_MODE | locks |
+------------+-----------+-------+
| NULL       | IX        |     1 |
| PRIMARY    | X         |    13 |
+------------+-----------+-------+
2 rows in set (0.003 sec)
```
```
SELECT DISTINCT LOCK_DATA FROM performance_schema.data_locks
WHERE OBJECT_NAME = 'book' ORDER BY 1;
```
```
+------------------------+
| LOCK_DATA              |
+------------------------+
| NULL                   |
|                      1 |
|                     10 |
|                     11 |
|                     12 |
|                      2 |
|                      3 |
|                      4 |
|                      5 |
|                      6 |
|                      7 |
|                      8 |
|                      9 |
| supremum pseudo-record |
+------------------------+
14 rows in set (0.001 sec)
```

- 终端 B：改一本完全不是刘慈欣的书
```
SET SESSION innodb_lock_wait_timeout = 5;
UPDATE book SET price = 88 WHERE book_id = 1;
```
```
Query OK, 0 rows affected (0.000 sec)

ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction
```

- 对照组：同样的「改一行、不提交」，只把 WHERE 换成主键：
- - 终端 A
```
ROLLBACK;
START TRANSACTION;
UPDATE book SET price = 100 WHERE book_id = 2;
```
```
Query OK, 0 rows affected (0.000 sec)

Query OK, 1 row affected (0.001 sec)
Rows matched: 1  Changed: 1  Warnings: 0
```

- - 终端 B
```
SELECT INDEX_NAME, LOCK_MODE, COUNT(*) AS locks
FROM performance_schema.data_locks
WHERE OBJECT_NAME = 'book'
GROUP BY INDEX_NAME, LOCK_MODE;

UPDATE book SET price = 88 WHERE book_id = 1;
```
```
+------------+---------------+-------+
| INDEX_NAME | LOCK_MODE     | locks |
+------------+---------------+-------+
| NULL       | IX            |     1 |
| PRIMARY    | X,REC_NOT_GAP |     1 |
+------------+---------------+-------+
2 rows in set (0.001 sec)

Query OK, 0 rows affected (0.000 sec)
Rows matched: 1  Changed: 0  Warnings: 0
```

- 这说明锁的范围由「怎么找行」决定，不由「找到了哪些行」决定。
A 只想改 3 本书，但它不知道哪些行相关，只能沿聚簇索引逐行扫，扫到哪行锁哪行 ——  LOCK_DATA 里 1 到 12 全在，包括那 9 本不是刘慈欣的书。它们没被修改，只是被扫过了，也被锁住了。

7. 用 SHOW INDEX FROM loan_big 看索引，说出 Cardinality 这一列是什么意思、为什么它是估算值。
```
+----------+------------+-----------------+--------------+-------------+-----------+-------------+----------+--------+------+------------+---------+---------------+---------+----------------------+
| Table    | Non_unique | Key_name        | Seq_in_index | Column_name | Collation | Cardinality | Sub_part | Packed | Null | Index_type | Comment | Index_comment | Visible | Expression           |
+----------+------------+-----------------+--------------+-------------+-----------+-------------+----------+--------+------+------------+---------+---------------+---------+----------------------+
| loan_big |          0 | PRIMARY         |            1 | loan_id     | A         |       99960 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_loan_due    |            1 | due_date    | A         |         713 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_loan_reader |            1 | reader_id   | A         |           7 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_r_date      |            1 | reader_id   | A         |           7 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_r_date      |            2 | borrow_date | A         |        1355 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_r_date      |            3 | due_date    | A         |        1370 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_r_date2     |            1 | reader_id   | A         |           7 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_r_date2     |            2 | due_date    | A         |        1377 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_r_date2     |            3 | borrow_date | A         |        1406 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_loan_borrow |            1 | borrow_date | A         |         698 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_loan_book   |            1 | book_id     | A         |          11 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL                 |
| loan_big |          1 | idx_borrow_ym   |            1 | NULL        | A         |           1 |     NULL |   NULL | YES  | BTREE      |         |               | YES     | year(`borrow_date`)  |
| loan_big |          1 | idx_borrow_ym   |            2 | NULL        | A         |          23 |     NULL |   NULL | YES  | BTREE      |         |               | YES     | month(`borrow_date`) |
+----------+------------+-----------------+--------------+-------------+-----------+-------------+----------+--------+------+------------+---------+---------------+---------+----------------------+
13 rows in set (0.003 sec)
```
- Cardinality 是「这一列大约有多少个不同值」。7 这个数说明优化器认为 reader_id 大约有 7 种取值，于是「一个等值条件能命中 1/7 左右的行」。
- 为什么是估算：InnoDB 不会为了统计去扫全表。它随机抽若干页（页数由 innodb_stats_persistent_sample_pages 控制），按抽样结果外推。所以：loan_big 的 reader_id 真实有 8 个不同值，Cardinality 写的是 7。

8. 把今天的实验记录写成 day32/index-experiment.md，至少包含三组「优化前 / 优化后」的 EXPLAIN 对比。
