# D033 Python 操作 MySQL

## 环境与连接
- venv + `pymysql` + `sqlalchemy` + `cryptography`（第三个漏了会报 sha256 认证失败）
- 密码别写进代码：`read_default_file="~/.my.cnf"`。PyMySQL 读的是 `[client]` 段，**不是 `[mysql]` 段**（`safe-updates` 那类写在 `[mysql]` 里它看不到）
- 显式参数比配置文件优先：`connect(user="root", read_default_file=...)` 里的 `user` 会盖掉文件里的值（`_config` 首句 `if arg: return arg`，按真值判断）

## 占位符与注入
- `%s` 占位，参数传元组；单参数要写 `(x,)`，那个逗号不能少
- 参数化 = 结构上不可能注入；字符串拼接 = 两秒被攻破
- 判据不是「结果对不对」，是「打印实际执行的 SQL 看长什么样」：拼接版被 payload 改掉结构，参数化版永远是 `LIKE %s`

## 事务
- `autocommit=False` 就必须显式 `commit()`，否则 `close()` 时整条回滚
- **PyMySQL 的 `with conn` 只调 `close()`，不 commit 也不 rollback**（`__exit__` 三行；v1.0.3 / 1.1.0 / 1.1.2 / 1.2.4 四版一致）
- MySQLdb 与 psycopg2 2.9+ 才是「正常退出提交、异常回滚」——同样的代码换驱动，事务行为直接变
- 正确写法：`with conn.cursor() as cur:` 管游标，`try / commit / except rollback / finally close` 管事务

## 从 sqlite3 迁过来
- 占位符 `?` → `%s`
- 两边默认都不自动提交，差别只在开关名字（`isolation_level` / `autocommit`）

## ORM
- `Mapped` + `mapped_column`（2.0 风格），`Session` 用 `with` 管生命周期
- `session.scalars(stmt)` 拿实体，`session.execute(stmt)` 拿行（元组）
- N+1：循环里访问关系 → `joinedload` / `selectinload`
- 写操作放查询之后：新插入的数据会改变后面的 `LIMIT` 与聚合结果，而且不报错

## 今天踩的坑
- **`datatime` 拼错** → `ModuleNotFoundError: No module named 'datatime'`。`datetime` = date + time 共享一个 t。判据：`ModuleNotFoundError` 是**模块名**不存在；`ImportError: cannot import name 'Y' from 'X'` 才是属性名写错
- **`class Book:` 漏了 `(Base)`** → 单跑 `models.py` 一声不响，`select(Book)` 才报 `ArgumentError: ... got <class 'models.Book'>`。判据：`m.Book.mro()` 里没有 `Base`、`dir(m.Book)` 里没有 `__table__`。**&#8203;类定义合法 ≠ 被框架登记**
- **`read_default_files` 多一个 s** → `create_engine()` 是惰性的，只收参数不连接，第一行 SQL 才炸 `TypeError: unexpected keyword argument`。判据：凡 `**kwargs` 接收的地方，拼错都要到「用它的那一刻」才报
- **`LIMIT 2` 不带 `ORDER BY`** → 返回 `5、2` 不是 `1、2`：`Covering index scan on book using idx_book_title`，二级索引叶子按 title 排，主键值跟着走
- **`fetchall()` 查空返回 `()`** 不是 `[]`：`DictCursorMixin` 只在有行时才重建成 list。判据：判空只写 `if not rows:`
- **payload 用 `-- ` 报 1064**：MySQL 的 `--` 后必须跟空格，`input()` 末尾空格被吞就退化成两个减号；换 `#`（行注释，不需要空格）
