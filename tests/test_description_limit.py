from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_rejects_oversized_description():
    response = client.post("/items", json={"title": "Ключі", "description": "а" * 2001})
    assert response.status_code == 422


def test_create_accepts_description_at_limit():
    response = client.post("/items", json={"title": "Ключі", "description": "а" * 2000})
    assert response.status_code == 201


def test_update_rejects_oversized_description():
    created = client.post("/items", json={"title": "Шарф"}).json()
    item_id = created["id"]
    response = client.patch(f"/items/{item_id}", json={"description": "а" * 2001})
    assert response.status_code == 422
