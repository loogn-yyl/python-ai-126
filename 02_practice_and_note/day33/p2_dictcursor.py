# p2_dictcursor.py 用 DictCursor 重写第 1 题，按 row["title"] 取值。
import pymysql
from pymysql.cursors import DictCursor

conn = pymysql.connect(
    host="127.0.0.1", port=3306, read_default_file="~/.my.cnf",
    database="bookloop", charset="utf8mb4",
    cursorclass=DictCursor,
)

try:
    with conn.cursor() as cur:
        cur.execute("SELECT book_id, title, price FROM book LIMIT 12")
        rows = cur.fetchall() 
        for row in rows:
            print(row["book_id"], row["title"], row["price"])
finally:
    conn.close()
