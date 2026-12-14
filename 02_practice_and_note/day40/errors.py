# errors.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from service import StockEmpty

async def stock_empty_handler(request: Request, exc: StockEmpty):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

def register_exception_handler(app: FastAPI):
    app.add_exception_handler(StockEmpty, stock_empty_handler)
