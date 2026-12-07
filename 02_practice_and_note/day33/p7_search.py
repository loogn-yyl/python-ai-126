# p7_search.py  用 SQLAlchemy 的 select + func 实现 D031 的「查询 2」——每个读者的姓名、借阅总数、未还数量。写出来之后和原生 SQL 版对比，哪个更清楚？
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session
from models import Loan, Reader, engine

unpaid = func.sum(case((Loan.return_date.is_(None), 1), else_=0))

with Session(engine) as session:
    stmt = (
        select(Reader.name, func.count(Loan.loan_id), unpaid)
        .select_from(Reader)
        .outerjoin(Loan, Reader.reader_id == Loan.reader_id)
        .group_by(Reader.reader_id, Reader.name)
        .order_by(unpaid.desc(), Reader.reader_id)
    )
    for name, total, n in session.execute(stmt):
        print(name, total, n)