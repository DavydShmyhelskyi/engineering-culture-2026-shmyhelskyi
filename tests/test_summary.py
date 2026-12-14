import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
TEST_KEY = "test-key-not-a-secret"


@pytest.fixture
def with_key(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", TEST_KEY)


def test_summary_without_key_is_rejected(with_key):
    assert client.get("/summary").status_code == 401


def test_summary_with_wrong_key_is_rejected(with_key):
    response = client.get("/summary", headers={"X-Internal-Key": "wrong"})
    assert response.status_code == 401


def test_summary_lists_items(with_key):
    client.post("/items", json={"title": "Парасолька"})
    response = client.get("/summary", headers={"X-Internal-Key": TEST_KEY})
    assert response.status_code == 200
    assert "Парасолька" in response.text


def test_summary_without_configured_key_is_503(monkeypatch):
    monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    response = client.get("/summary", headers={"X-Internal-Key": TEST_KEY})
    assert response.status_code == 503
