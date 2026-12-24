# tests/test_todos.py
import uuid
import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# 防呆：测试绝不能连正式库 todo_service
assert os.getenv("DB_NAME", "").startswith("test_"), (
    "DB_NAME 必须指向测试库，例如 DB_NAME=test_todo_service python -m pytest -q"
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from main import app

client = TestClient(app)

def _register_and_login(username: str) -> str:
    password = "abc12345"
    r = client.post("/auth/register", json={"username": username, "password": password})
    assert r.status_code == 201, r.text
    r = client.post("/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

def test_register_login_create_todo():
    token = _register_and_login(f"u_{uuid.uuid4().hex[:8]}")
    r = client.post(
        "/todos",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "pytest 建的", "priority": 2},
    )
    assert r.status_code == 201, r.text
    assert "user_id" not in r.json()

def test_b_cannot_touch_a_todo():
    token_a = _register_and_login(f"a_{uuid.uuid4().hex[:8]}")
    token_b = _register_and_login(f"b_{uuid.uuid4().hex[:8]}")

    r = client.post(
        "/todos",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"title": "A 的待办", "priority": 1},
    )
    todo_id = r.json()["id"]

    for method in ("patch", "delete"):
        r = getattr(client, method)(
            f"/todos/{todo_id}",
            headers={"Authorization": f"Bearer {token_b}"},
            **({"json": {"title": "篡改"}} if method == "patch" else {}),
        )
        assert r.status_code == 404, (method, r.status_code, r.text)

def test_no_token_401():
    r = client.get("/todos")
    assert r.status_code == 401
