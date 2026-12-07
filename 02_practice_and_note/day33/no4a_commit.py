import pymysql

conn = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    database="bookloop",
    charset="utf8mb4",
    read_default_file="~/.my.cnf",
    autocommit=False,
)

try:
    with conn.cursor() as cur:    
        # 借书：插一条记录
        cur.execute(              
            "INSERT INTO loan (book_id, reader_id, borrow_date, due_date) "
            "VALUES (%s, %s, %s, %s)",
            (2, 3, "2026-12-01", "2026-12-15"), 
        )
        # 更新
        cur.execute(
            "UPDATE reader SET status = 1 WHERE reader_id = %s", (3,)
        )
    conn.commit()
    print("提交成功")
except Exception as e:
    conn.rollback()    # 出错全撤
    print("回滚：", e)
    raise
finally:
    conn.close()
