from datetime import date, datetime, timedelta, timezone

import boto3
from moto import mock_aws

from app.db.database import Base, SessionLocal, engine
from app.db.models import SyncRun
from app.services.aws.billing import (
    fetch_cost_explorer_data,
    is_cost_explorer_cache_fresh,
)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_cost_explorer_cache_freshness():
    db = SessionLocal()
    try:
        assert is_cost_explorer_cache_fresh(db, cache_hours=6) is False

        recent = SyncRun(
            mode="aws",
            scenario="live",
            status="success",
            finished_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        db.add(recent)
        db.commit()
        assert is_cost_explorer_cache_fresh(db, cache_hours=6) is True

        recent.finished_at = datetime.now(timezone.utc) - timedelta(hours=8)
        db.commit()
        assert is_cost_explorer_cache_fresh(db, cache_hours=6) is False
    finally:
        db.close()


@mock_aws
def test_fetch_cost_explorer_data_with_moto(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SECURITY_TOKEN", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")

    session = boto3.Session(region_name="us-east-1")
    result = fetch_cost_explorer_data(session, today=date(2026, 12, 27))
    assert "estimated_monthly_spend_usd" in result
    assert "previous_month_spend_usd" in result
    assert isinstance(result["daily_costs"], list)
    assert isinstance(result["service_costs"], list)
