from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload
from models import Book, engine

# ---------- 查：select + where + scalars ----------
with Session(engine) as session:
    stmt=(
        select(Book)
        .where(Book.price > 60)
        .order_by(Book.price.desc())
        .limit(3)
    )
    for b in session.scalars(stmt):
        print(b.book_id, b.title, b.price)

# ---------- 关系 + 聚合 ----------
with Session(engine) as session:
    stmt = (
        select(Book)
        .options(joinedload(Book.publisher))
        .where(Book.category == "科幻")
    )
    for b in session.scalars(stmt):
        print(b.title, "→", b.publisher.name)

with Session(engine) as session:
    stmt = (
        select(Book.category, func.count().label("本数"), func.avg(Book.price).label("均价"))
        .group_by(Book.category)
        .order_by(func.count().desc())
    )
    for category, cnt, avg in session.execute(stmt):
        print(f"{category:6s} {cnt:3d}  {avg:.2f}")

# ---------- 增：add + commit（先清旧数据，保证能重复跑） ----------
with Session(engine) as session:
    old = session.scalars(select(Book).where(Book.isbn == "9787111000001")).first()
    if old:
        session.delete(old)
        session.commit()
    book = Book(
        isbn="9787111000001",
        title="数据库系统概念",
        author="西尔伯沙茨",
        pub_id=3,
        category="计算机",
        price=Decimal("99.00"),
        total_copies=2,
    )
    session.add(book)
    session.commit()
    print("新书 id =", book.book_id)

# ---------- 改：改属性 + commit，跑完改回去 ----------
with Session(engine) as session:
    book = session.get(Book, 2)
    print("改之前：", book.price)
    book.price = Decimal("25.00")
    session.commit()
    book.price = Decimal("23.00")
    session.commit()

# ---------- 删：delete（按 isbn 查，别写死主键） ----------
with Session(engine) as session:
    book = session.scalars(select(Book).where(Book.isbn == "9787111000001")).first()
    if book:
        bid = book.book_id
        session.delete(book)
        session.commit()
        print("已删除 book_id =", bid)
