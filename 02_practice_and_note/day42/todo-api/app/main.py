# main.py
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from middleware import request_log
from routers import auth, todos

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(
    title="待办事项 API",
    version="1.0.0",
    description="第 6 周阶段项目：注册 / 登录 / 待办增删改查。",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],   # 别写 ["*"] 配 credentials
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(request_log)

app.include_router(auth.router)
app.include_router(todos.router)


@app.get("/health", tags=["运维"])
def health():
    return {"status": "ok"}


@app.exception_handler(SQLAlchemyError)
async def on_db_error(request: Request, exc: SQLAlchemyError):
    logging.getLogger("todo").exception("数据库错误")
    return JSONResponse(
        status_code=500,
        content={"detail": "服务端数据库错误，请稍后再试"},
    )