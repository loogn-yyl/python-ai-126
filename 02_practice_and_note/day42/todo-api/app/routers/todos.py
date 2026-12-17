# routers/todos.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, case
from sqlalchemy.orm import Session
import json

from deps import get_current_user, get_db
from models import Todo, User
from schemas import TodoIn, TodoOut, TodoPage, TodoPatch
from cache import cache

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
    q: str | None = Query(None, min_length=1, max_length=50, description="标题关键字"),
    limit: int = Query(default=20, ge=1, le=100),
    page: int = Query(default=1, ge=1),
    # offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cond = [Todo.user_id == user.id]
    if done is not None:
        cond.append(Todo.done == done)
    if q:
        cond.append(Todo.title.like(f"%{q}%"))

    offset = (page - 1) * limit

    total = db.scalar(select(func.count()).select_from(Todo).where(*cond)) or 0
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
    cache.delete(f"todo:stats:{user.id}")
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
    cache.delete(f"todo:stats:{user.id}")
    db.refresh(todo)
    return todo

@router.delete("/{todo_id}", status_code=204)
def delete_todo(todo_id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    todo = _get_own_todo(todo_id, db, user)
    db.delete(todo)
    db.commit()
    cache.delete(f"todo:stats:{user.id}")

@router.get("/stats")
def todo_stats(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    key = f"todo:stats:{user.id}"
    cached = cache.get(key)
    if cached:
        return json.loads(cached)
    
    row = db.execute(
        select(
            func.count().label("total"),
            func.sum(case((Todo.done.is_(True), 1), else_=0)).label("done"),
        ).where(Todo.user_id == user.id)
    ).one()
    total = row.total or 0
    done = int(row.done or 0)
    result = {"total": total, "done": done, "todo": total - done}
    cache.setex(key, 30, json.dumps(result))
    return result

@router.put("/{todo_id}", response_model=TodoOut)
def put_todo(
    todo_id: int,
    body: TodoIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    todo = _get_own_todo(todo_id, db, user)
    todo.title = body.title
    todo.priority = body.priority
    db.commit()
    cache.delete(f"todo:stats:{user.id}")
    db.refresh(todo)
    return todo

@router.put("/{todo_id}/done", response_model=TodoOut)
def set_done(
    todo_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    todo = _get_own_todo(todo_id, db, user)
    todo.done = True
    db.commit()
    cache.delete(f"todo:stats:{user.id}")
    db.refresh(todo)
    return todo