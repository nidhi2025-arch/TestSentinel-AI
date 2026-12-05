from fastapi.testclient import TestClient

from app.main import app


def test_health_and_request_id():
    with TestClient(app) as client:
        response = client.get("/health", headers={"X-Request-ID": "test-correlation"})
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.headers["X-Request-ID"] == "test-correlation"


def test_readiness_checks_database():
    with TestClient(app) as client:
        response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["checks"]["database"] == "ok"


def test_system_info_is_safe():
    with TestClient(app) as client:
        response = client.get("/api/v1/system/info")
    body = response.json()
    assert body["llm_provider"] == "mock"
    assert "api_key" not in str(body).lower()
    assert "database_url" not in body


def test_root_and_validation_response():
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        response = client.post("/health", json={"unexpected": True})
    assert response.status_code == 405
