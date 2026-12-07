# p6_echo_joinedload.py 把 echo=True 打开，统计第 5 题那个循环一共发了几条 SQL。然后加 joinedload，再数一次。把两次的数字记下来。
from sqlalchemy import select, create_engine
from sqlalchemy.orm import Session, joinedload
from models import Book, engine

engine = create_engine(echo=True)

category = input("请输入类别：")

with Session(engine) as session:
    stmt = (
        select(Book)
        .options(joinedload(Book.publisher))
        .where(Book.category == category)
    )
    for b in session.scalars(stmt):
        print(b.title, "→", b.publisher.name)
