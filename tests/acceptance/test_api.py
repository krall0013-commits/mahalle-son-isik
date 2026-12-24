from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_echo_endpoint_reports_decision_required():
    response = client.post("/echoes")
    assert response.status_code == 501
    assert response.json()["detail"]["code"] == "DECISION_REQUIRED"


def test_recovery_endpoint_reports_decision_required():
    response = client.post(
        "/recovery/lost-bags/00000000-0000-0000-0000-000000000001/recover"
    )
    assert response.status_code == 501
    assert response.json()["detail"]["code"] == "DECISION_REQUIRED"
