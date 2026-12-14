import pytest
from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def export_dir(tmp_path, monkeypatch):
    path = tmp_path / "exports"
    monkeypatch.setattr(reports, "EXPORT_DIR", str(path))
    return path


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.text.splitlines()[0] == "id,title,status,created_at"
    assert "Перший" in response.text
    assert "Другий" in response.text


def test_export_stays_inside_export_dir(export_dir, tmp_path):
    storage.clear()
    client.post("/items", json={"title": "Запис"})

    response = client.get("/reports/export.csv", params={"filename": "../escape.csv"})

    assert response.status_code == 200
    assert not (tmp_path / "escape.csv").exists()
    assert (export_dir / "escape.csv").exists()
