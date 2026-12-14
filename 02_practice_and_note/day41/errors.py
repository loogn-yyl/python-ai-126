# errors.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from service import StockEmpty

async def stock_empty_handler(request: Request, exc: StockEmpty):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

async def integrity_error_handler(request: Request, exc: IntegrityError):
    code = exc.orig.args[0] if exc.orig.args else None
    print(f"[IntegrityError] code={code} {exc.orig}")

    if code == 1062:
        return JSONResponse(status_code=409, content={"detail": "数据已存在：唯一约束冲突"})
    if code == 1452:
        return JSONResponse(status_code=404, content={"detail": "引用的记录不存在：外键约束失败"})
    return JSONResponse(status_code=500, content={"detail": "数据完整性错误"})

def register_exception_handler(app: FastAPI):
    app.add_exception_handler(StockEmpty, stock_empty_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
