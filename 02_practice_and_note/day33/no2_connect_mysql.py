import pymysql
from pymysql.cursors import DictCursor

conn = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    database="bookloop",
    charset="utf8mb4",
    read_default_file="~/.my.cnf",
    cursorclass=DictCursor,
)

try:
    with conn.cursor() as cur:
        cur.execute("SELECT book_id, title FROM book ORDER BY book_id LIMIT 2")
        for row in cur.fetchall():
            print(row["book_id"], row["title"])
finally:
    conn.close()
