# auth.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from deps import get_db
from models import Reader
from security import hash_password, verify_password, creater_token

router = APIRouter(prefix="/auth", tags=["认证"])

class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=30)
    phone: str = Field(pattern=r"^1[3-9]\d{9}$")
    password: str = Field(min_length=6, max_length=64)

class LoginIn(BaseModel):
    phone: str = Field(pattern=r"^1[3-9]\d{9}$")
    password: str = Field(min_length=6, max_length=64)

@router.post("/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    exists = db.scalar(select(Reader).where(Reader.phone == data.phone))
    if exists:
        raise HTTPException(status_code=409, detail="这个手机号已经注册过了")
    reader = Reader(name=data.name, phone=data.phone,
                    password_hash=hash_password(data.password))
    db.add(reader)
    db.commit()
    db.refresh(reader)
    return {"id": reader.id, "name": reader.name}

@router.post("/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    reader = db.scalar(select(Reader).where(Reader.phone == data.phone))
    # 不存在和密码错统一返回 401
    if reader is None or not verify_password(data.password, reader.password_hash):
        raise HTTPException(401, "手机号或密码不对")
    return {"access_token": creater_token(reader.id), "token_type": "bearer"}
