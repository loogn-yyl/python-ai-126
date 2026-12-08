# service.py
from sqlalchemy import select, update
from sqlalchemy.orm import joinedload

from cache import cache
from db import SessionLocal, engine
from models import Base, Book, Loan, Publisher, Reader

from datetime import datetime

def get_book(book_id: int) -> dict | None:
    key = f"book:{book_id}"

    hit, val = cache.get(key)
    if hit:
        print(f"[缓存命中] {key}")
        return val

    # 缓存没命中：先抢锁，只有一个请求去查库，其余等着复用结果
    if not cache.lock(key):
        val = cache.wait_and_retry(key)
        if val is not None:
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

        loan = Loan(book_id=book_id, reader_id=reader_id)
        s.add(loan)
        s.flush()                                  # 拿自增 id，事务还没提交

    # 事务提交成功之后，才让缓存失效
    cache.delete(f"book:{book_id}", "book:list")
    cache.delete_pattern("hot:*")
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

    cache.delete(f"book:{book_id}", "book:list")
    return {"loan_id": loan_id, "book_id": book_id, "stock_added": 1}


def hot_books(top: int = 5) -> list[tuple[str, int]]:
    """用 ZSET 做借阅次数排行榜：ZINCRBY 在借书时累加。"""
    key = "hot:books"
    raw = cache.r.zrevrange(key, 0, top - 1, withscores=True)
    return [(name, int(score)) for name, score in raw]


def bump_hot(title: str):
    """借书成功时调用，把这本书的分数 +1（ZSET 的原子自增）。"""
    cache.r.zincrby("hot:books", 1, title)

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
            # …… 共 12 本，其余按 D030 的 seed.sql 补齐
        ])
        s.add_all([
            Reader(name="张伟", phone="13800000001"),
            Reader(name="李娜", phone="13800000002"),
            # …… 共 8 位
        ])
    print("重建完成：6 家出版社 / 12 本书 / 8 位读者")
