# p3b_inject.py 复现 SQL 注入：写一段拼接 SQL 的代码，输入 x%' OR '1'='1' #
import pymysql

conn = pymysql.connect(
    host="127.0.0.1", port=3306, read_default_file="~/.my.cnf",
    database="bookloop", charset="utf8mb4",
)

try:
    with conn.cursor() as cur:
        kw = input("书名关键字：")
        sql = "SELECT book_id, title, price FROM WHERE title LIKE %s"
        print("实际执行的 SQL：", sql)
        print("参数：", (f"%{kw}%",))
        cur.execute(sql, (f"%{kw}%",))
        rows = cur.fetchall() 
        print(len(rows), "行")
finally:
    conn.close()
