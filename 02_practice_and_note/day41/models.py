# models.py
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (BigInteger, DateTime, ForeignKey, Numeric,
                        String, func)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Publisher(Base):
    __tablename__ = "publisher"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    books: Mapped[list["Book"]] = relationship(back_populates="publisher")


class Book(Base):
    __tablename__ = "book"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), index=True)
    author: Mapped[str] = mapped_column(String(50))
    # Numeric 对应 MySQL 的 DECIMAL，金额绝不用 Float
    price: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    stock: Mapped[int] = mapped_column(default=0)
    category: Mapped[str] = mapped_column(String(20), index=True)
    publisher_id: Mapped[int] = mapped_column(ForeignKey("publisher.id"))

    publisher: Mapped["Publisher"] = relationship(back_populates="books")
    loans: Mapped[list["Loan"]] = relationship(back_populates="book")


class Reader(Base):
    __tablename__ = "reader"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    phone: Mapped[str] = mapped_column(String(20), unique=True)

    loans: Mapped[list["Loan"]] = relationship(back_populates="reader")

    password_hash: Mapped[str] = mapped_column(String(200), server_default="")


class Loan(Base):
    __tablename__ = "loan"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True,
                                    autoincrement=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"), index=True)
    reader_id: Mapped[int] = mapped_column(ForeignKey("reader.id"), index=True)
    loan_date: Mapped[datetime] = mapped_column(DateTime,
                                                server_default=func.now())
    return_date: Mapped[datetime | None] = mapped_column(DateTime,
                                                         nullable=True)

    book: Mapped["Book"] = relationship(back_populates="loans")
    reader: Mapped["Reader"] = relationship(back_populates="loans")
    