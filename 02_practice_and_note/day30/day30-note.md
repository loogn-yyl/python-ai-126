## D030 DML 与单表查询
- 灌了 20 条借阅数据，seed.sql 已提交
- SELECT 执行顺序：FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
- 三个坑：NULL 用 IS NULL 不能 =NULL；AND 优先于 OR 要加括号；LIMIT 深分页越翻越慢
- 二十题全部完成，但有一些题考虑不完整：
  1. 第 5 题可以使用 BETWEEN，用了 >= AND <=
  2. 第 12 题没考虑 price IS NOT NULL，这句恒真、当前无用；它的价值是防「字段以后改成可空」
  3. 第 16 题一开始是先打出第一页，查出第一页的 loan_id 都大于 15，再用 WHERE loan_id < 16 来打出第二页 —— 可以直接用 LIMIT 5, 5