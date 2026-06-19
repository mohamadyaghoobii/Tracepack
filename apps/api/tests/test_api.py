from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rules():
    response = client.get("/api/rules")
    assert response.status_code == 200
    assert len(response.json()) >= 5


def test_examples():
    response = client.get("/api/examples")
    assert response.status_code == 200
    assert len(response.json()) >= 3


def test_package_json_analysis():
    response = client.post("/api/analyze", json={"content": '{"dependencies":{"express":"latest"}}', "input_type": "package_json"})
    assert response.status_code == 200
    data = response.json()
    assert data["package_count"] == 1
    assert data["severity_counts"]["medium"] >= 1


def test_secret_analysis():
    response = client.post("/api/analyze", json={"content": "API_TOKEN=demo_token_replace_me", "input_type": "env"})
    assert response.status_code == 200
    data = response.json()
    assert data["secret_signal_count"] >= 1
    assert data["severity_counts"]["high"] >= 1
