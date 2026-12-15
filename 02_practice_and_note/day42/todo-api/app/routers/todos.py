# routers/todos.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from deps import get_current_user, get_db
from models import Todo, User
from schemas import TodoIn, TodoOut, TodoPage, TodoPatch

router = APIRouter(prefix="/todos", tags=["待办"])


def _get_own_todo(todo_id: int, db: Session, user: User) -> Todo:
    """拿一条待办，且必须是我的。所有单条操作都走这里。"""
    todo = db.get(Todo, todo_id)
    # 不存在 和 不是我的 → 都返回 404
    # 返回 403 就等于告诉对方「这个 id 存在，只是不给你改」
    if todo is None or todo.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "待办不存在")
    return todo


@router.get("", response_model=TodoPage)
def list_todos(
    done: bool | None = Query(default=None, description="只看已完成/未完成"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cond = [Todo.user_id == user.id]
    if done is not None:
        cond.append(Todo.done == done)

    total = db.scalar(select(func.count()).select_from(Todo).where(*cond))
    rows = db.scalars(
        select(Todo).where(*cond)
        .order_by(Todo.created_at.desc(), Todo.id.desc())
        .limit(limit).offset(offset)
    ).all()
    return TodoPage(items=rows, total=total, limit=limit, offset=offset)


@router.post("", response_model=TodoOut, status_code=201)
def create_todo(body: TodoIn, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    # user_id 从 token 来，不从 body 来
    todo = Todo(**body.model_dump(), user_id=user.id)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.patch("/{todo_id}", response_model=TodoOut)
def patch_todo(todo_id: int, body: TodoPatch,
               db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    todo = _get_own_todo(todo_id, db, user)
    # exclude_unset：只改「客户端真传了」的字段
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(todo, k, v)
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/{todo_id}", status_code=204)
def delete_todo(todo_id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    todo = _get_own_todo(todo_id, db, user)
    db.delete(todo)
    db.commit()