from fastapi.testclient import TestClient

from app.main import app, services

client = TestClient(app)


def setup_module() -> None:
    services["ingestion"].load(services["settings"].transaction_data_path)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_overview() -> None:
    response = client.get("/api/overview")
    assert response.status_code == 200
    payload = response.json()
    assert payload["monthly_income"] == 32000.0
    assert len(payload["insights"]) >= 1


def test_assistant() -> None:
    response = client.post("/api/assistant", json={"question": "Why did my spending increase this month?"})
    assert response.status_code == 200
    payload = response.json()
    assert "spending increase" in payload["answer"].lower()
    assert len(payload["supporting_facts"]) >= 1
