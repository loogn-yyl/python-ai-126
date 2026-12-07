from decimal import Decimal
from datetime import date
from sqlalchemy import String, Numeric, SmallInteger, Date, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Publisher(Base):
    __tablename__ = "publisher"

    pub_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    city: Mapped[str] = mapped_column(String(40), default="")

    books: Mapped[list["Book"]] = relationship(back_populates="publisher")

class Book(Base):
    __tablename__ = "book"

    book_id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str] = mapped_column(String(13), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(80))
    pub_id: Mapped[int] = mapped_column(ForeignKey("publisher.pub_id"))
    category: Mapped[str] = mapped_column(String(20), default="未分类")
    price: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=Decimal("0.00"))
    total_copies: Mapped[int] = mapped_column(SmallInteger, default=1)

    publisher: Mapped["Publisher"] = relationship(back_populates="books")

class Reader(Base):
    __tablename__ = "reader"

    reader_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(40))
    phone: Mapped[str] = mapped_column(String(11))
    reg_date: Mapped[date] = mapped_column(Date)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)

class Loan(Base):
    __tablename__ = "loan"

    loan_id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.book_id"))
    reader_id: Mapped[int] = mapped_column(ForeignKey("reader.reader_id"))
    borrow_date: Mapped[date] = mapped_column(Date)
    due_date: Mapped[date] = mapped_column(Date)
    return_date: Mapped[date | None] = mapped_column(Date, nullable=True)

engine = create_engine(
    "mysql+pymysql://root@127.0.0.1:3306/bookloop?charset=utf8mb4",
    echo=False,
    connect_args={"read_default_file": "~/.my.cnf"},
)
