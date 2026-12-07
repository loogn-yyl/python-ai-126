## D033 Python 操作 MySQL
- 环境：venv + pymysql + sqlalchemy + cryptography（第三个漏了会报 sha256 认证失败）
- 占位符 %s，参数传元组；单参数要写 (x,) 那个逗号不能少
- 参数化 = 结构上不可能注入；字符串拼接 = 两秒被攻破
- 事务：autocommit=False 就必须 commit，否则 close 时回滚；PyMySQL 的 with conn 只调 close()，不 commit 也不 rollback（MySQLdb / psycopg2 才是 commit/rollback）
- 从 sqlite3 迁过来：占位符 ? → %s；两边默认都不自动提交，差别在开关名字（isolation_level / autocommit）
- ORM：Mapped/mapped_column（2.0 风格），Session，scalars vs execute
- N+1 问题：循环里访问关系 → 用 joinedload / selectinload
- 今天踩的坑：<写真实的>