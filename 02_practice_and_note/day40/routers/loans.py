# loans.py
from fastapi import APIRouter
from pydantic import BaseModel

from service import borrow

router = APIRouter(prefix="/loans", tags=["借阅"])

class LoanIn(BaseModel):
    reader_id: int
    book_id: int

@router.post("", status_code=201)
def create_loan(data: LoanIn):
    return borrow(data.reader_id, data.book_id)