"""day33/raw_sql.py —— pymysql 版：连接、游标、参数化、事务

跑法：cd ~/python-learn/02_practice_and_note/day33 && python3 raw_sql.py
第 3 题会停一下等输入，直接回车就用默认的注入 payload。
"""
import pymysql
from pymysql.cursors import DictCursor


def connect(**extra):
    """统一入口。user / password 不写死，交给 ~/.my.cnf 的 [client] 段。
    显式写 user="root" 会盖掉配置文件里的值（_config 首句 if arg: return arg）。
    """
    return pymysql.connect(
        host="127.0.0.1",
        port=3306,
        database="bookloop",
        charset="utf8mb4",
        read_default_file="~/.my.cnf",
        **extra,
    )


# ---------- 第 1 题：普通游标，按主键顺序取全部 ----------
def q1_list_books():
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT book_id, title, price FROM book ORDER BY book_id")
            rows = cur.fetchall()
        print(f"共 {len(rows)} 本")
        for book_id, title, price in rows:
            print(book_id, title, price)      # 不用宽度对齐：中文宽度算不准
    finally:
        conn.close()


# ---------- 第 2 题：DictCursor，按列名取值 ----------
def q2_dict_cursor(category="科幻"):
    conn = connect()
    try:
        with conn.cursor(DictCursor) as cur:
            cur.execute(
                "SELECT book_id, title, price FROM book "
                "WHERE category = %s ORDER BY book_id",
                (category,),
            )
            rows = cur.fetchall()
        if not rows:                          # 查空时返回的是 ()，不是 []
            print(f"{category}：0 本")
            return
        print(f"{category}：{len(rows)} 本")
        for row in rows:
            print(row["book_id"], row["title"], row["price"])
    finally:
        conn.close()


# ---------- 第 3 题：拼接版 vs 参数化版，判据是「SQL 长什么样」 ----------
def q3_injection(kw=None):
    if kw is None:
        kw = input("书名关键词（直接回车用注入 payload）：").strip()
    if not kw:
        kw = "x%' OR '1'='1' #"                # 结尾用 #，别用 --（后面必须跟空格）

    conn = connect()
    try:
        # 反面：字符串拼接
        sql_bad = f"SELECT book_id, title FROM book WHERE title LIKE '%{kw}%'"
        print("\n[拼接版] 实际执行的 SQL：", sql_bad)
        with conn.cursor() as cur:
            cur.execute(sql_bad)               # args 为 None 时不格式化，% 原样进 SQL
            bad = cur.fetchall()
        print(f"[拼接版] 返回 {len(bad)} 行")

        # 正面：参数化
        sql_ok = "SELECT book_id, title FROM book WHERE title LIKE %s"
        params = (f"%{kw}%",)
        print("\n[参数化] 实际执行的 SQL：", sql_ok, "参数 =", params)
        with conn.cursor() as cur:
            cur.execute(sql_ok, params)
            ok = cur.fetchall()
        print(f"[参数化] 返回 {len(ok)} 行")
    finally:
        conn.close()


# ---------- 第 4 题：借书，三条语句要么全成要么全撤 ----------
def q4_borrow(book_id: int, reader_id: int) -> None:
    conn = connect(autocommit=False)          # 本来就是默认值，写出来给读代码的人看
    try:
        with conn.cursor() as cur:
            # ① 扣库存：条件写在 WHERE 里，不查再改
            cur.execute(
                "UPDATE book SET total_copies = total_copies - 1 "
                "WHERE book_id = %s AND total_copies > 0",
                (book_id,),
            )
            if cur.rowcount == 0:
                raise RuntimeError(f"book_id={book_id} 库存不足或不存在")

            # ② 插借阅记录：reader_id 不存在时，这里撞外键 1452
            cur.execute(
                "INSERT INTO loan (book_id, reader_id, borrow_date, due_date) "
                "VALUES (%s, %s, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY))",
                (book_id, reader_id),
            )

            # ③ 标记读者在借
            cur.execute("UPDATE reader SET status = 1 WHERE reader_id = %s", (reader_id,))
        conn.commit()                          # 事务边界握在自己手里
        print(f"借书成功：book_id={book_id} reader_id={reader_id}")
    except Exception as e:
        conn.rollback()                        # ① 已经执行过了，必须撤掉
        print(f"回滚：{type(e).__name__}: {e}")
    finally:
        conn.close()


def stock_of(book_id):
    """查当前库存，用来证明「回滚真的发生了」。"""
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT total_copies FROM book WHERE book_id = %s", (book_id,))
            row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


if __name__ == "__&#8203;main__":
    print("=" * 10, "第 1 题 普通游标", "=" * 10)
    q1_list_books()

    print("\n" + "=" * 10, "第 2 题 DictCursor", "=" * 10)
    q2_dict_cursor()

    print("\n" + "=" * 10, "第 3 题 注入对照", "=" * 10)
    q3_injection()

    print("\n" + "=" * 10, "第 4 题 事务回滚", "=" * 10)
    before = stock_of(2)
    print("借之前 book_id=2 库存：", before)
    q4_borrow(2, 999)                          # 999 号读者不存在，第三条语句撞外键
    after = stock_of(2)
    print("借之后 book_id=2 库存：", after)
    print("库存没变就是回滚成功：", "是" if before == after else "否")
