from fastapi.testclient import TestClient

from app.main import app
from app.schemas import ActionItem, MessageDraft


client = TestClient(app)


def test_run_scenario(monkeypatch):
    def fake_plan(_scenario, _risks, _resources):
        return (
            [
                ActionItem(
                    role="Incident Commander",
                    summary="Coordinate response",
                    checklist=["Verify comms", "Deploy resources"],
                )
            ],
            [
                MessageDraft(
                    audience="Residents",
                    channel="SMS",
                    body="Stay alert and follow instructions.",
                )
            ],
        )

    monkeypatch.setattr("app.main.build_action_plan", fake_plan)

    payload = {
        "hazard": "wildfire",
        "severity": 0.6,
        "location": "Testville",
        "population": 12000,
    }

    response = client.post("/api/scenario", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["hazard"] == "wildfire"
    assert data["location"] == "Testville"
    assert len(data["risk_summary"]) > 0
    assert len(data["resource_needs"]) > 0
    assert data["action_plan"][0]["role"] == "Incident Commander"
    assert data["communication"][0]["channel"] == "SMS"
