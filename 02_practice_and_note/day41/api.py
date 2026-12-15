# api.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from errors import register_exception_handler
from middleware import setup_middlewares
from routers import books, readers, loans, auth

app = FastAPI(title="library API", version="0.2.0")

setup_middlewares(app)
register_exception_handler(app)

app.include_router(books.router)
app.include_router(readers.router)
app.include_router(loans.router)
app.include_router(auth.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    # allow_origins=["http://localhost:9999"],    # 练习 7 临时改 9999
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
