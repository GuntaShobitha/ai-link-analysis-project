from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["success"] is True

def test_rejects_non_http_url():
    response = client.post("/link-analysis", json={"url": "ftp://example.com"})
    assert response.status_code == 422
