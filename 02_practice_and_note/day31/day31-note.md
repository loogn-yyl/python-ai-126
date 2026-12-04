## D031 多表查询
- JOIN = 笛卡尔积 + 条件过滤；忘写 ON 会得到 行数相乘 的结果
- INNER 只留匹配；LEFT 留左表全部；RIGHT 不用；MySQL 没有 FULL OUTER
- ON vs WHERE：LEFT JOIN 时条件放 WHERE 会把左表全留变成 INNER 效果
- LEFT JOIN 计数要用 COUNT(右表主键)，不能用 COUNT(*)
- 找「没有关联的」用 LEFT JOIN + IS NULL，比 NOT IN 安全
- 五条报表查询全部跑通，最卡的是第 __ 条：<原因>