# schemas.py
from pydantic import BaseModel, Field

class BookOut(BaseModel):
    id: int
    title: str
    author: str
    price: float
    stock: int
    category: str
    publisher_id: int
    model_config = {"from_attributes": True}

class BookIn(BaseModel):
    title: str
    author: str = "佚名"
    price: float = 0
    stock: int = 1
    category: str = "未分类"
    publisher_id: int = 1

class LoanOut(BaseModel):
    loan_id: int
    book_id: int
    reader_id: int

class LoanIn(BaseModel):
    book_id: int = Field(..., ge=1)
    # reader_id: int = Field(..., ge=1)

class ReaderIn(BaseModel):
    name: str = Field(min_length=1, max_length=30)
    phone: str = Field(pattern=r"^1[3-9]\d{9}$")