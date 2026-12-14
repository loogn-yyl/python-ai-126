# api.py
from fastapi import FastAPI

from errors import register_exception_handler
from middleware import setup_middlewares
from routers import books, readers, loans

app = FastAPI(title="library API", version="0.2.0")

setup_middlewares(app)
register_exception_handler(app)

app.include_router(books.router)
app.include_router(readers.router)
app.include_router(loans.router)
