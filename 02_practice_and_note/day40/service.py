# service.py
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import joinedload

from cache import cache
from db import SessionLocal, engine
from models import Base, Book, Loan, Publisher, Reader


def get_book(book_id: int) -> dict | None:
    key = f"book:{book_id}"

    hit, val = cache.get(key)
    if hit:
        print(f"[缓存命中] {key}")
        return val

    # 缓存没命中：先抢锁，只有一个请求去查库，其余等着复用结果
    if not cache.lock(key):
        hit, val = cache.wait_and_retry(key)
        if hit:
            print(f"[等锁复用] {key}")
            return val
        # 等不到就自己查，别卡死

    try:
        with SessionLocal() as s:
            book = s.scalars(
                select(Book).options(joinedload(Book.publisher))
                .where(Book.id == book_id)
            ).first()

            if book is None:
                cache.set_null(key)         # 防穿透：把「没有」也缓存起来
                print(f"[空值缓存] {key}")
                return None

            data = {
                "id": book.id, "title": book.title, "author": book.author,
                "price": str(book.price),   # Decimal 不能直接 JSON 序列化
                "stock": book.stock, "category": book.category,
                "publisher": book.publisher.name,
            }
            ttl = cache.set(key, data)
            print(f"[缓存未命中] 从数据库读 {key}，写入 TTL={ttl}s")
            return data
    finally:
        cache.unlock(key)


class StockEmpty(Exception):
    """库存不足。"""


def borrow(reader_id: int, book_id: int) -> dict:
    with SessionLocal() as s, s.begin():          # s.begin() 出异常自动 rollback
        # 关键：把「库存 > 0」写进 WHERE，让数据库在一行 SQL 里完成判断和扣减
        rst = s.execute(
            update(Book)
            .where(Book.id == book_id, Book.stock > 0)
            .values(stock=Book.stock - 1)
        )
        if rst.rowcount == 0:
            # 要么书不存在，要么库存已经是 0
            raise StockEmpty(f"book_id={book_id} 库存不足或不存在")

        # 顺手把书名取出来，待会儿要给排行榜用
        title = s.scalar(select(Book.title).where(Book.id == book_id))

        loan = Loan(book_id=book_id, reader_id=reader_id)
        s.add(loan)
        s.flush()                                  # 拿自增 id，事务还没提交

    # 事务提交成功之后，才让缓存失效
    cache.delete(f"book:{book_id}")
    # 排行榜是 ZSET：zincrby 自己会重排，不需要删掉重建
    cache.zincrby("hot:books", 1, title)
    print(f"[缓存失效] 已删除 book:{book_id}")
    return {"loan_id": loan.id, "book_id": book_id, "reader_id": reader_id}


def give_back(loan_id: int) -> dict:
    with SessionLocal() as s, s.begin():
        loan = s.get(Loan, loan_id)
        if loan is None:
            raise ValueError(f"loan_id={loan_id} 不存在")
        if loan.return_date is not None:
            raise ValueError(f"loan_id={loan_id} 已经还过了")

        loan.return_date = datetime.now()
        s.execute(update(Book).where(Book.id == loan.book_id)
                  .values(stock=Book.stock + 1))
        book_id = loan.book_id

    cache.delete(f"book:{book_id}")
    return {"loan_id": loan_id, "book_id": book_id, "stock_added": 1}


def hot_books(top: int = 5) -> list[tuple[str, int]]:
    """用 ZSET 做借阅次数排行榜：分数在 borrow 里用 ZINCRBY 累加。"""
    return [(name, int(score)) for name, score in cache.ztop("hot:books", top)]


def seed():
    Base.metadata.drop_all(engine)      # 演示用；生产环境绝不许这么干
    Base.metadata.create_all(engine)

    with SessionLocal() as s, s.begin():
        pubs = [Publisher(name=n) for n in
                ["人民文学出版社", "重庆出版社", "机械工业出版社",
                 "电子工业出版社", "中信出版社", "上海译文出版社"]]
        s.add_all(pubs)
        s.flush()

        s.add_all([
            Book(title="三体", author="刘慈欣", price="23.00", stock=4,
                 category="科幻", publisher_id=pubs[1].id),
            Book(title="数据库系统概念", author="Silberschatz", price="99.00",
                 stock=2, category="计算机", publisher_id=pubs[2].id),
            Book(title="活着", author="余华", price="28.00", stock=5,
                 category="小说", publisher_id=pubs[0].id),
            Book(title="算法导论", author="科尔曼", price="128.00", stock=2,
                 category="计算机", publisher_id=pubs[2].id),
            Book(title="Python编程 从入门到实践", author="埃里克·马瑟斯",
                 price="89.00", stock=6, category="计算机",
                 publisher_id=pubs[2].id),
            Book(title="深入理解计算机系统", author="布莱恩特", price="139.00",
                 stock=2, category="计算机", publisher_id=pubs[3].id),
            Book(title="百年孤独", author="马尔克斯", price="39.50", stock=3,
                 category="外国文学", publisher_id=pubs[5].id),
            Book(title="人类简史", author="尤瓦尔·赫拉利", price="68.00",
                 stock=4, category="历史", publisher_id=pubs[4].id),
            Book(title="西游记", author="吴承恩", price="49.00", stock=2,
                 category="古典文学", publisher_id=pubs[0].id),
            Book(title="三体Ⅲ·死神永生", author="刘慈欣", price="38.00",
                 stock=3, category="科幻", publisher_id=pubs[1].id),
            Book(title="重构", author="马丁·福勒", price="79.00", stock=1,
                 category="计算机", publisher_id=pubs[2].id),
            Book(title="未来简史", author="尤瓦尔·赫拉利", price="68.00",
                 stock=2, category="历史", publisher_id=pubs[4].id),
        ])
        s.add_all([
            Reader(name="张三", phone="13800001111"),
            Reader(name="李四", phone="13900002222"),
            Reader(name="王五", phone="13700003333"),
            Reader(name="赵六", phone="13600004444"),
            Reader(name="孙七", phone="13500005555"),
            Reader(name="周八", phone="13400006666"),
            Reader(name="吴九", phone="13300007777"),
            Reader(name="郑十", phone="13200008888"),
        ])

    # 重建了库就必须清掉旧缓存，否则 show 会读到上一次的库存
    cache.delete_pattern("*")
    print("重建完成：6 家出版社 / 12 本书 / 8 位读者")
