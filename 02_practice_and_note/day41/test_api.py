# test_api.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from api import app
from models import Base, Book
from deps import get_db

TEST_URL = "sqlite:///./test.db"
test_engine = create_engine(TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# 每次跑都重建
Base.metadata.drop_all(test_engine)
Base.metadata.create_all(test_engine)
with TestingSessionLocal() as s, s.begin():
    s.add(Book(title="假书", author="测试", price=1, stock=1, category="测试",
               publisher_id=1))

client = TestClient(app)
r = client.get("/books")
print(r.status_code)
print(r.json())

app.dependency_overrides.clear()