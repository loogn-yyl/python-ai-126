# readers.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from deps import get_db, get_reader
from models import Reader
from schemas import ReaderIn

router = APIRouter(prefix="/readers", tags=["读者"])

@router.get("/{reader_id}/loans")
def reader_loans(reader=Depends(get_reader)):
    return {"name": reader.name, "phone": reader.phone}

@router.post("", status_code=201)
def create_reader(data: ReaderIn, db: Session = Depends(get_db)):
    reader = Reader(name=data.name, phone=data.phone)
    db.add(reader)
    db.commit()
    db.refresh(reader)
    return {"id": reader.id, "name": reader.name}