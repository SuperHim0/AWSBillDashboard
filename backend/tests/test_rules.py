from fastapi.testclient import TestClient
from moto import mock_aws

from app.core.config import settings
from app.db.database import Base, engine
from app.main import app
from app.services.engine.rules import evaluate_alerts, evaluate_optimizations


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_rules_detect_cost_ec2_and_free_tier_warnings():
    resources = [
        {
            "resource_id": "i-123",
            "name": "test-box",
            "resource_type": "EC2",
            "region": "us-west-2",
            "state": "running",
            "billable_risk": "HIGH",
            "estimated_monthly_cost_usd": 30.0,
            "why_billable": "t3.medium is not Free Tier eligible.",
        },
        {
            "resource_id": "eip-123",
            "name": "unused-ip",
            "resource_type": "EIP",
            "region": "us-east-1",
            "state": "unattached",
            "billable_risk": "MEDIUM",
            "estimated_monthly_cost_usd": 3.6,
            "why_billable": "Unattached EIP bills ~$3.60/mo.",
        },
    ]
    free_tier = [("Amazon EC2", "hrs", 650.0, 750.0, "hrs", 86.7, 740.0)]

    opts = evaluate_optimizations(resources)
    assert len(opts) == 2
    assert opts[0]["action_type"] == "STOP_EC2"
    assert opts[1]["action_type"] == "RELEASE_EIP"

    alerts = evaluate_alerts(5.25, resources, free_tier)
    codes = {a["rule_code"] for a in alerts}
    assert {"COST_GT_ZERO", "UNEXPECTED_EC2", "NEW_BILLABLE_RESOURCE", "FREE_TIER_WARNING"} <= codes


@mock_aws
def test_live_sync_endpoint_end_to_end_with_moto(monkeypatch):
    monkeypatch.setattr(settings, "app_mode", "aws")
    monkeypatch.setattr(settings, "aws_profile", None)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SECURITY_TOKEN", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")

    with TestClient(app) as client:
        res = client.post("/api/v1/sync")
        assert res.status_code == 200
        assert res.json()["mode"] == "aws"

        summary = client.get("/api/v1/dashboard/summary")
        assert summary.status_code == 200
        assert summary.json()["mode"] == "aws"
