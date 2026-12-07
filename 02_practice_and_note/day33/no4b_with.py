# day33/no4b_with.py
# ⚠️ 反面教材：with conn 不提交事务。
# PyMySQL 的 __exit__ 只调 close()（v1.0.3–1.2.4 四版一致），
# 未提交的事务随断连整条回滚——不报错，数据静默消失。
# 正确写法见 no4a_commit.py（显式 commit / rollback）。
import pymysql

conn = pymysql.connect(
    host="127.0.0.1", port=3306, read_default_file="~/.my.cnf",
    database="bookloop", charset="utf8mb4",
)

with conn:                        # ← 只是「结束自动 close」，没有 commit
    with conn.cursor() as cur:    
        cur.execute(              
            "INSERT INTO loan (book_id, reader_id, borrow_date, due_date) "
            "VALUES (%s, %s, %s, %s)",
            (2, 4, "2026-12-02", "2026-12-16"), 
        )

# 出了 with 之后：
#   1) 连接已关，再发 SQL 报 pymysql.err.Error: Already closed
#   2) 这条 INSERT 从未提交，服务端已回滚
# 验证：SHOW TABLE STATUS LIKE 'loan'\G 看 Auto_increment（自增值不退回）
