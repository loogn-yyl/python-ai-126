# p1_conn.py 建虚拟环境，装三个包，用 pymysql 连上 bookloop 库，查出 12 本书的书名和价格。
import pymysql

conn = pymysql.connect(
    host="127.0.0.1", port=3306, read_default_file="~/.my.cnf",
    database="bookloop", charset="utf8mb4",
)

try:
    with conn.cursor() as cur:
        cur.execute("SELECT book_id, title, price FROM book LIMIT 12")
        rows = cur.fetchall() 
        for row in rows:
            print(row)
finally:
    conn.close()
