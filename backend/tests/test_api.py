from fastapi.testclient import TestClient

from app.db.database import Base, engine
from app.main import app


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_sync_and_dashboard_summary_risk_scenario():
    with TestClient(app) as client:
        sync_res = client.post("/api/v1/sync", json={"scenario": "risk"})
        assert sync_res.status_code == 200
        assert sync_res.json()["scenario"] == "risk"

        summary = client.get("/api/v1/dashboard/summary")
        assert summary.status_code == 200
        data = summary.json()
        assert data["safetyLevel"] == "critical"
        assert data["estimatedMonthlySpendUsd"] == 14.82
        assert data["activeEc2Count"] == 1
        assert data["unacknowledgedAlertsCount"] == 3


def test_resources_filtering_and_alert_ack():
    with TestClient(app) as client:
        client.post("/api/v1/sync", json={"scenario": "risk"})

        west_res = client.get("/api/v1/resources", params={"region": "us-west-2"})
        assert west_res.status_code == 200
        items = west_res.json()
        assert len(items) == 1
        assert items[0]["type"] == "EC2"

        ack_res = client.post("/api/v1/alerts/alt-risk-1/ack")
        assert ack_res.status_code == 200
        assert ack_res.json()["isAcknowledged"] is True


def test_action_requires_explicit_confirmation():
    with TestClient(app) as client:
        client.post("/api/v1/sync", json={"scenario": "risk"})

        denied = client.post(
            "/api/v1/actions/execute",
            json={"recommendationId": "opt-risk-1", "confirmed": False},
        )
        assert denied.status_code == 400

        approved = client.post(
            "/api/v1/actions/execute",
            json={"recommendationId": "opt-risk-1", "confirmed": True},
        )
        assert approved.status_code == 200
        assert approved.json()["status"] == "executed"
