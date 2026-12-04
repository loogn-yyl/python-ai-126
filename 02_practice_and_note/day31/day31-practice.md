1. 查询 1 · 每个出版社的书数、平均价、最贵的一本多少钱。要求：一本书都没有的出版社也要出现（书数显示 0）。按书数降序。注意：本 seed 6 家出版社都有书，所以 0 那行看不到——想看就先插一家：INSERT INTO publisher VALUES (99, '测试社', '北京');，跑完会多一行「测试社 | 0 | NULL | NULL」。
```
SELECT p.name AS 出版社, COUNT(b.book_id) AS 书数, ROUND(AVG(b.price), 2) AS 平均价, MAX(b.price) AS 最高价
FROM publisher p
JOIN book b ON b.pub_id = p.pub_id
GROUP BY p.pub_id
ORDER BY 书数 DESC;
```
```
+-----------------------+--------+-----------+-----------+
| 出版社                | 书数   | 平均价    | 最高价    |
+-----------------------+--------+-----------+-----------+
| 重庆出版社            |      3 |     31.00 |     38.00 |
| 机械工业出版社        |      3 |     98.67 |    128.00 |
| 人民文学出版社        |      2 |     54.35 |     59.70 |
| 中信出版社            |      2 |     68.00 |     68.00 |
| 电子工业出版社        |      1 |    139.00 |    139.00 |
| 译林出版社            |      1 |     39.50 |     39.50 |
+-----------------------+--------+-----------+-----------+
6 rows in set (0.001 sec)
```

2. 查询 2 · 每个读者的姓名、借阅总数、未还数量、逾期数量。逾期定义：未归还 且 due_date 早于 2026-12-01。一次没借过的读者也要出现。按未还数量降序。
```
SELECT r.name AS 读者姓名,
       COUNT(l.loan_id) AS 借阅总数,
       SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS 未还数量,
       SUM(CASE WHEN return_date IS NULL AND due_date < '2026-12-01' 
                THEN 1 ELSE 0 END) AS 逾期数量
FROM reader r
LEFT JOIN loan l ON r.reader_id = l.reader_id
GROUP BY r.reader_id, 读者姓名
ORDER BY 未还数量 DESC;
```
```
+--------------+--------------+--------------+--------------+
| 读者姓名     | 借阅总数     | 未还数量     | 逾期数量     |
+--------------+--------------+--------------+--------------+
| 张三         |            5 |            3 |            3 |
| 王五         |            3 |            3 |            2 |
| 周八         |            2 |            2 |            1 |
| 吴九         |            2 |            2 |            0 |
| 郑十         |            2 |            2 |            0 |
| 赵六         |            2 |            1 |            1 |
| 孙七         |            1 |            1 |            0 |
| 钱十一       |            0 |            1 |            0 |
| 孙十二       |            0 |            1 |            0 |
| 李十三       |            0 |            1 |            0 |
| 周十四       |            0 |            1 |            0 |
| 李四         |            3 |            0 |            2 |
+--------------+--------------+--------------+--------------+
12 rows in set (0.001 sec)
```

3. 查询 3 · 借过「科幻」类图书的读者姓名，以及他们借过的科幻书数量。按数量降序。要求用子查询写（两种写法都试：IN 和 EXISTS）。
- IN:
```
SELECT r.name AS 读者姓名, COUNT(l.loan_id) AS 科幻书数量
FROM reader r
JOIN loan l ON r.reader_id = l.reader_id
WHERE l.book_id IN (
  SELECT book_id FROM book b
  WHERE b.category = '科幻'
)
GROUP BY 读者姓名
ORDER BY 科幻书数量 DESC;
```
```
+--------------+-----------------+
| 读者姓名     | 科幻书数量      |
+--------------+-----------------+
| 张三         |               2 |
| 李四         |               1 |
| 郑十         |               1 |
| 王五         |               1 |
| 孙七         |               1 |
+--------------+-----------------+
5 rows in set (0.001 sec)
```

- EXISTS:
```
SELECT r.name AS 读者姓名, COUNT(l.loan_id) AS 科幻书数量
FROM reader r
JOIN loan l ON r.reader_id = l.reader_id
WHERE EXISTS (
  SELECT 1 FROM book b
  WHERE l.book_id = b.book_id AND b.category = '科幻'
)
GROUP BY 读者姓名
ORDER BY 科幻书数量 DESC;
```
```
+--------------+-----------------+
| 读者姓名     | 科幻书数量      |
+--------------+-----------------+
| 张三         |               2 |
| 李四         |               1 |
| 郑十         |               1 |
| 王五         |               1 |
| 孙七         |               1 |
+--------------+-----------------+
5 rows in set (0.001 sec)
```

4. 查询 4 · 每个分类的借阅次数和逾期次数。要求：按分类分组，但要连到 loan 表；没有借阅记录的分类也要出现（次数显示 0）。
```
SELECT b.category AS 分类, 
       COUNT(l.loan_id) AS 借阅次数,
       SUM(CASE WHEN l.return_date IS NULL AND l.due_date < '2026-12-01' 
                THEN 1 ELSE 0 END) AS 逾期数量
FROM book b
LEFT JOIN loan l ON b.book_id = l.book_id
GROUP BY 分类;
```
```
+--------------+--------------+--------------+
| 分类         | 借阅次数     | 逾期数量     |
+--------------+--------------+--------------+
| 历史         |            3 |            1 |
| 古典文学     |            3 |            0 |
| 外国文学     |            2 |            1 |
| 科幻         |            6 |            1 |
| 计算机       |            6 |            1 |
+--------------+--------------+--------------+
5 rows in set (0.001 sec)
```

5. 查询 5 · 找出「借了书但全部未归还」的读者（即该读者的借阅记录里没有一条 return_date 非空）。显示姓名和未还数量。这题有两种解法，写出至少一种并说明另一种思路。
- 解法一：
```
SELECT r.name AS 姓名, COUNT(*) AS 未还数量
FROM reader r
LEFT JOIN loan l ON r.reader_id = l.reader_id
GROUP BY r.reader_id, r.name
HAVING COUNT(l.loan_id) > 0
   AND SUM(CASE WHEN l.return_date IS NULL THEN 1 ELSE 0 END) = COUNT(l.loan_id);
```
```
+--------+--------------+
| 姓名   | 未还数量     |
+--------+--------------+
| 王五   |            3 |
| 孙七   |            1 |
| 周八   |            2 |
| 吴九   |            2 |
| 郑十   |            2 |
+--------+--------------+
5 rows in set (0.001 sec)
```

- 解法二：
```
SELECT r.name AS 姓名, COUNT(l.loan_id) AS 未还数量
FROM reader r
JOIN loan l ON r.reader_id = l.reader_id
WHERE NOT EXISTS (
    SELECT 1 FROM loan l2
    WHERE l2.reader_id = r.reader_id AND l2.return_date IS NOT NULL
)
GROUP BY r.reader_id, r.name
```