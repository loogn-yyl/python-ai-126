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