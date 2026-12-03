## D030 DML 与单表查询
- 灌了 20 条借阅数据，seed.sql 已提交（book 的 available 已补，等于 total_copies）
- SELECT 执行顺序：FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
- 三个坑：NULL 用 IS NULL 不能 =NULL；AND 优先于 OR 要加括号；LIMIT 深分页越翻越慢

## 预期 ≠ 实际（三道）
1. 第 20 题：原以为 ___ 行，实际「只写 return_date IS NULL」14 行、「只写 due_date < '2026-12-01'」9 行、「两个都写」4 行。
2. 第 7 题 HAVING COUNT(*) > 2：原以为 ___ 行，实际 1 行 —— 只有《三体》（book_id=2）借过 3 次。
3. 第 16 题：原以为 WHERE loan_id < 16 和 LIMIT 5,5 是等价写法，实际是巧合。

## 三处自评的结论
- 第 5 题：BETWEEN 与 >= AND <= 在数字上完全等价，写哪种都对；坑只在 DATETIME 列（右侧被补成 00:00:00，当天记录全漏）。
- 第 12 题：price 是 NOT NULL，`WHERE price IS NOT NULL` 恒真、当前无用；它的价值是防「字段以后改成可空」。
- 第 16 题：不是优化问题，是错法 —— 键集分页的锚点必须是 ORDER BY 那一列，主键只是碰巧和借阅日期同序。
