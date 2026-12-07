"""输入 x%' OR '1'='1' # ，只输出 ()"""
import pymysql

conn = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    database="bookloop",
    charset="utf8mb4",
    read_default_file="~/.my.cnf",
)

try:
    with conn.cursor() as cur:
        name = input("书名关键字：")
        cur.execute(
            "SELECT book_id, title FROM book WHERE title LIKE %s",
            (f"%{name}%",),
        )
        print(cur.fetchall())
finally:
    conn.close()
