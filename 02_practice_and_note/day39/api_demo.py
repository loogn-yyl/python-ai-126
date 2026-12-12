# 最小的服务，起服务 uvicorn api:app --reload
# 然后在浏览器打开 http://127.0.0.1:8000
from fastapi import FastAPI
# from fastapi import Query

app = FastAPI()

@app.get("/")
def root():
    return {"hello": "world"}

@app.get("/books/{book_id}")
def read_book(book_id: int):
    return {"book_id": book_id}

@app.get("/search")
def search(keyword: str, page: int = 1, size: int = 10):
    return {"keyword": keyword, "page": page, "size": size}

# @app.get("/search")
# def search(
#     keyword: str = Query(..., min_length=1, max_length=50),
#     page: int = Query(1, ge=1, le=1000),
#     size: int = Query(10, ge=1, le=100),
# ):
#     return {"keyword": keyword, "page": page, "size": size}

for r in app.routes:
    print(getattr(r, "path", r), getattr(r, "methods", ""))
