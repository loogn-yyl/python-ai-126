# schemas.py
from pydantic import BaseModel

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