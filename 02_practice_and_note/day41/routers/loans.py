# loans.py
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from deps import get_db
from models import Book, Reader
from schemas import LoanIn, LoanOut
from service import StockEmpty, borrow, give_back

router = APIRouter(prefix="/loans", tags=["借阅"])

@router.post("", status_code=201, response_model=LoanOut)
def create_loan(payload: LoanIn, db: Session = Depends(get_db)):
    if db.get(Book, payload.book_id) is None:
        raise HTTPException(status_code=404, detail=f"book_id={payload.book_id} 不存在")
    if db.get(Book, payload.reader_id) is None:
        raise HTTPException(status_code=404, detail=f"reader_id={payload.reader_id} 不存在")
    try:
        return borrow(payload.reader_id, payload.book_id)
    except StockEmpty:
        raise HTTPException(status_code=409, detail=f"book_id={payload.book_id} 库存为 0")

@router.post("/{loan_id}/return")
def return_loan(loan_id: int = Path(..., ge=1)):
    try:
        return give_back(loan_id)
    except ValueError as e:
        msg = str(e)    # 临时方案
        if "不存在" in msg:
            raise HTTPException(404, msg)
        raise HTTPException(409, msg)
