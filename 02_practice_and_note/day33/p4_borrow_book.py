# p4_borrow_book.py 写一个「借书」函数，用事务保证「插借阅记录 + 改读者状态」要么全成。故意在第二步制造一个异常（比如传入不存在的 reader_id），确认第一步被回滚了。
import pymysql

def borrow(book_id: int, reader_id: int) -> None:
    conn = pymysql.connect(
        host="127.0.0.1", port=3306, read_default_file="~/.my.cnf",
        database="bookloop", charset="utf8mb4",
        autocommit=False,
        )
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE book SET total_copies = total_copies -1 "
                "WHERE book_id = %s AND total_copies > 0", (book_id,)
                )
            if cur.rowcount == 0:
                raise RuntimeError("库存不足")
            cur.execute(
                "INSERT INTO loan (book_id, reader_id, borrow_date, due_date) "
                "VALUES (%s, %s, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY))",
                (book_id, reader_id)
            )
            cur.execute("UPDATE reader SET status = 1 WHERE reader_id = %s", (reader_id,))
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

borrow(2, 999)
# mysql> SELECT book_id, total_copies FROM book WHERE book_id = 2;
# +---------+--------------+
# | book_id | total_copies |
# +---------+--------------+
# |       2 |            5 |
# +---------+--------------+
# 1 row in set (0.001 sec)

# mysql> SELECT COUNT(*) AS 孤儿记录 FROM loan WHERE reader_id = 999;
# +--------------+
# | 孤儿记录     |
# +--------------+
# |            0 |
# +--------------+
# 1 row in set (0.001 sec)