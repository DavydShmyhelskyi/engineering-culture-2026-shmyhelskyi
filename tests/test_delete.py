from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_deleted_item_disappears_from_list():
    storage.clear()
    item_id = client.post("/items", json={"title": "Зайвий запис"}).json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get("/items").json() == []


def test_second_delete_returns_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Зайвий запис"}).json()["id"]
    client.delete(f"/items/{item_id}")

    assert client.delete(f"/items/{item_id}").status_code == 404
