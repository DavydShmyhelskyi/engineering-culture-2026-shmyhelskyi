"""Інтеграційні тести ендпойнтів: помилкові відповіді сервісу."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_empty_title_is_rejected_with_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_created_item_gets_default_status_new():
    storage.clear()

    response = client.post("/items", json={"title": "Нове"})

    assert response.status_code == 201
    assert response.json()["status"] == "new"
