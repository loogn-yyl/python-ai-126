## D031 多表查询
- JOIN = 笛卡尔积 + 条件过滤；忘写 ON 会得到 行数相乘 的结果
- INNER 只留匹配；LEFT 留左表全部；RIGHT 不用；MySQL 没有 FULL OUTER
- ON vs WHERE：LEFT JOIN 时条件放 WHERE，左表的空行会被筛掉，效果退化成 INNER
- LEFT JOIN 计数要用 COUNT(右表主键)：右表被补出空行时 COUNT(*) 会把空行数成 1；内连接里两者等价，随便用
- 反连接 LEFT JOIN + IS NULL 只否定「这一条边」，分不清「没借科幻」和「没借书」；要拆开就用 EXISTS + NOT EXISTS
- NOT IN 比 NOT EXISTS 危险：子查询结果里只要有一个 NULL，整个条件变成 UNKNOWN，一行都不返回
- 五条报表查询全部跑通。最卡的是第 5 条：一开始只写 LEFT JOIN + SUM(CASE)，没加 HAVING，算出来的是「每人未还几本」；另一版把条件挪进 WHERE，分母被删掉，「全部」就没法比了
