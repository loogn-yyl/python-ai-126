# p5_find_print.py 用 SQLAlchemy 定义 Publisher / Book 两个模型，跑通「按分类查书 + 打印出版社名」。
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from models import Book, engine

category = input("请输入类别：")

with Session(engine) as session:
    stmt = (
        select(Book)
        .options(joinedload(Book.publisher))
        .where(Book.category == category)
    )
    for b in session.scalars(stmt):
        print(b.title, "→", b.publisher.name)
