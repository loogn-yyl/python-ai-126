# routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from config import JWT_EXPIRE_MINUTES
from deps import get_current_user, get_db
from models import User
from schemas import LoginIn, RegisterIn, TokenOut, UserOut
from security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    user = User(username=body.username,
                password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:            # 1062 撞 uk_username
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "用户名已被占用")
    db.refresh(user)                  # 拿回自增 id 和 created_at
    return user


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username))
    # 用户不存在 and 密码不对 → 同一句话、同一个状态码
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "用户名或密码错误")
    return TokenOut(access_token=create_token(user.id),
                    expires_in=JWT_EXPIRE_MINUTES * 60)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user