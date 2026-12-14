# readers.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from deps import get_db, get_reader

router = APIRouter(prefix="/readers", tags=["读者"])

@router.get("/{reader_id}/loans")
def reader_loans(reader=Depends(get_reader)):
    return {"name": reader.name, "phone": reader.phone}