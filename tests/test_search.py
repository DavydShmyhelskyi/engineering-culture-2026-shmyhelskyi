from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _titles(params):
    return [item["title"] for item in client.get("/items", params=params).json()]


def _fill():
    storage.clear()
    client.post("/items", json={"title": "Чорна парасолька"})
    client.post("/items", json={"title": "Ключі від квартири"})
    client.post("/items", json={"title": "Синя ПАРАСОЛЬКА"})


def test_search_ignores_case():
    _fill()

    assert sorted(_titles({"q": "парасолька"})) == ["Синя ПАРАСОЛЬКА", "Чорна парасолька"]


def test_search_works_with_status_filter():
    _fill()

    assert len(_titles({"q": "парасолька", "status": "new"})) == 2
    assert _titles({"q": "парасолька", "status": "done"}) == []


def test_empty_query_returns_everything():
    _fill()

    assert len(_titles({"q": ""})) == 3
    assert len(_titles({})) == 3
