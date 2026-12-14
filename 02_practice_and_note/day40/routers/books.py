# books.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from deps import get_db, Pagination
from models import Book
from schemas import BookOut

router = APIRouter(prefix="/books", tags=["图书"])

@router.get("", response_model=list[BookOut])
def list_books(pg: Pagination = Depends(Pagination), db: Session = Depends(get_db)):
    rows = db.scalars(select(Book).offset(pg.offset).limit(pg.size)).all()
    return rows

@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"没有 id={book_id} 的书")
    return book

@router.post("", status_code=201)
def create_book(
    title: str,
    author: str = "佚名",
    price: float = 0,
    stock: int = 1,
    category: str = "未分类",
    publisher_id: int = 1,
    db: Session = Depends(get_db),
):
    b = Book(title= title, author=author, price=price, stock=stock, category=category, publisher_id=publisher_id)
    db.add(b)
    db.commit()
    db.refresh(b)
    return {"id": b.id}
