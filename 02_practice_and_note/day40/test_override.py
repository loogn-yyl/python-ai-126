# test_override.py 假依赖
from fastapi.testclient import TestClient
from api import app
from deps import get_db

def fake_db():
    yield None

app.dependency_overrides[get_db] = fake_db
client = TestClient(app, raise_server_exceptions=False)

r = client.get("/books")
print(r.status_code)       # 500
app.dependency_overrides.clear()