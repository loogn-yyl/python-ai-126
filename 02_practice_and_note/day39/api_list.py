from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="library API", version="0.1.0")

# 唯一的数据源：一本字典。进程重启就归零
BOOKS: list[dict] = [
    {"id": 1, "title": "三体", "author": "刘慈欣", "stock": 4},
    {"id": 2, "title": "活着", "author": "余华", "stock": 5},
    {"id": 3, "title": "算法导论", "author": "科尔曼", "stock": 2},
]

class BookIn(BaseModel):
    title: str = Field(min_length=1, max_length=50)
    author: str = Field(min_length=1, max_length=30)
    stock: int = Field(ge=0, le=99, default=1)    # ge 即 '>='， ge=0 表示大于等于 0

class BookOut(BaseModel):
    id: int
    title: str
    author: str
    stock: int

class StockIn(BaseModel):
    stock: int = Field(ge=0)

def find_book(book_id: int) -> dict | None:
    return next((b for b in BOOKS if b["id"] == book_id), None)

def get_hot():
    return sorted(BOOKS, key=lambda b: b["stock"], reverse=True)[:2]

@app.get("/books", response_model=list[BookOut])
def list_books(author: str | None = None):
    items = BOOKS
    if author:
        items = [b for b in items if b["author"] == author]
    return items

@app.get("/books/hot")
def hot_books():
    return get_hot()

@app.get("/books/{book_id}", response_model=BookOut)
def get_book(book_id: int):
    book = find_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"没有 id={book_id} 的书")
    return book

@app.post("/books", response_model=BookOut, status_code=201)
def create_book(data: BookIn):
    new_id = max((b["id"] for b in BOOKS), default=0) + 1
    book = {"id": new_id, **data.model_dump()}
    BOOKS.append(book)
    return book

@app.put("/books/{book_id}", response_model=BookOut)
def update_book(book_id: int, data: BookIn):
    book = find_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"没有 id={book_id} 的书")
    book.update(data.model_dump())
    return book

@app.delete("/books/{book_id}", response_model=BookOut)
def delete_book(book_id: int):
    book = find_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"没有 id={book_id} 的书")
    BOOKS.remove(book)
    return book

@app.patch("/books/{book_id}", response_model=BookOut)
def patch_stock(book_id: int, data: StockIn):
    book = find_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"没有 id={book_id} 的书")
    book["stock"] = data.stock
    return book
