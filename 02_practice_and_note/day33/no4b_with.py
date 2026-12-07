import pymysql

conn = pymysql.connect(
    host="127.0.0.1", port=3306, read_default_file="~/.my.cnf",
    database="bookloop", charset="utf8mb4",
)

with conn:                        # 正常结束就 commit，抛异常就 rollback
    with conn.cursor() as cur:    
        cur.execute(              
            "INSERT INTO loan (book_id, reader_id, borrow_date, due_date) "
            "VALUES (%s, %s, %s, %s)",
            (2, 4, "2026-12-02", "2026-12-16"), 
        )
    # 出了 with 就是一条提交
# with 会关闭 conn
