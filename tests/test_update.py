from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_partial_update_keeps_other_fields():
    storage.clear()
    body = {"title": "Парасоля", "description": "Синя"}
    item_id = client.post("/items", json=body).json()["id"]

    response = client.patch(f"/items/{item_id}", json={"status": "done"})

    assert response.status_code == 200
    assert response.json()["status"] == "done"
    assert response.json()["title"] == "Парасоля"
    assert response.json()["description"] == "Синя"


def test_update_of_unknown_item_returns_404():
    storage.clear()

    assert client.patch("/items/999", json={"status": "done"}).status_code == 404
