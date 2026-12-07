import pymysql

conn = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    database="bookloop",
    charset="utf8mb4",
    read_default_file="~/.my.cnf",
)

try:
    with conn.cursor() as cur:    # 拿游标
        cur.execute(              # 执行
            "SELECT book_id, title, price FROM book WHERE category = %s",
            ("科幻",),             # 参数用元组传，注意逗号
        )
        rows = cur.fetchall()      # 取结果 
        for row in rows:
            print(row)
finally:
    conn.close()                   # 关连接
