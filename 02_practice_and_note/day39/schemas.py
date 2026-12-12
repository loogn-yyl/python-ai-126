from pydantic import BaseModel, Field

class ReaderIn(BaseModel):
    name: str = Field(..., min_length=2, max_length=30, description="读者姓名")
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="11 位手机号")

class ReaderOut(BaseModel):
    id: int
    name: str
    phone: str

class BookOut(BaseModel):
    id: int
    title: str
    author: str
    price: str
    stock: int
    catagory: str
    