# loans.py
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from deps import get_db, get_current_reader
from models import Book, Reader
from schemas import LoanIn, LoanOut
from service import StockEmpty, borrow, give_back

router = APIRouter(prefix="/loans", tags=["借阅"])

@router.post("", status_code=201, response_model=LoanOut)
def create_loan(
    data: LoanIn,
    reader: Reader = Depends(get_current_reader),
    db: Session = Depends(get_db),
):
    book = db.get(Book, data.book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"book_id={book.book_id} 不存在")
    try:
        return borrow(reader.id, data.book_id)
    except StockEmpty:
        raise HTTPException(status_code=409, detail=f"book_id={book.book_id} 库存为 0")

@router.post("/{loan_id}/return")
def return_loan(loan_id: int = Path(..., ge=1)):
    try:
        return give_back(loan_id)
    except ValueError as e:
        msg = str(e)    # 临时方案
        if "不存在" in msg:
            raise HTTPException(404, msg)
        raise HTTPException(409, msg)
