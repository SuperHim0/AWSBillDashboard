from datetime import datetime, timezone

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import (
    AlertRecord,
    CostSnapshot,
    FreeTierUsage,
    RecommendationRecord,
    ResourceInventory,
    SyncRun,
)
from app.services.aws.billing import (
    fetch_cost_explorer_data,
    fetch_free_tier_usage,
    is_cost_explorer_cache_fresh,
)
from app.services.aws.inventory import scan_all_regions
from app.services.aws.session import create_boto3_session, mask_account_id
from app.services.engine.rules import evaluate_alerts, evaluate_optimizations


def run_live_aws_sync(db: Session, force_cost_explorer: bool = False) -> SyncRun:
    """Sync billing (cached), Free Tier, and multi-region inventory from AWS."""
    now = datetime.now(timezone.utc)
    session = create_boto3_session()
    sts = session.client("sts")
    account_masked = mask_account_id(str(sts.get_caller_identity()["Account"]))

    # Cost Explorer cache guard ($0.01/request protection)
    if not force_cost_explorer and is_cost_explorer_cache_fresh(db):
        prev = (
            db.query(SyncRun)
            .filter(SyncRun.mode == "aws", SyncRun.status == "success")
            .order_by(desc(SyncRun.id))
            .first()
        )
        mtd_spend = prev.estimated_monthly_spend_usd if prev else 0.0
        prev_spend = prev.previous_month_spend_usd if prev else 0.0
        prev_costs = (
            db.query(CostSnapshot).filter(CostSnapshot.sync_run_id == prev.id).all()
            if prev
            else []
        )
        daily_costs = [
            (c.label, c.amount_usd) for c in prev_costs if c.granularity == "DAILY"
        ]
        service_costs = [
            (c.label, c.amount_usd, c.percent_of_total)
            for c in prev_costs
            if c.granularity == "SERVICE"
        ]
    else:
        ce_data = fetch_cost_explorer_data(session)
        mtd_spend = ce_data["estimated_monthly_spend_usd"]
        prev_spend = ce_data["previous_month_spend_usd"]
        daily_costs = ce_data["daily_costs"]
        service_costs = ce_data["service_costs"]

    free_tier = fetch_free_tier_usage(session)
    resources = scan_all_regions(session)
    optimizations = evaluate_optimizations(resources)
    alerts = evaluate_alerts(
        estimated_monthly_spend_usd=mtd_spend,
        resources=resources,
        free_tier=free_tier,
        warning_pct=settings.free_tier_warning_percent,
        critical_pct=settings.free_tier_critical_percent,
    )

    db.query(AlertRecord).delete()
    db.query(RecommendationRecord).delete()

    sync_run = SyncRun(
        mode="aws",
        scenario="live",
        status="success",
        account_id_masked=account_masked,
        estimated_monthly_spend_usd=mtd_spend,
        previous_month_spend_usd=prev_spend,
        started_at=now,
        finished_at=now,
    )
    db.add(sync_run)
    db.flush()

    for label, amt in daily_costs:
        db.add(CostSnapshot(sync_run_id=sync_run.id, granularity="DAILY", label=label, amount_usd=amt))
    for svc, amt, pct in service_costs:
        db.add(
            CostSnapshot(
                sync_run_id=sync_run.id,
                granularity="SERVICE",
                label=svc,
                amount_usd=amt,
                percent_of_total=pct,
            )
        )
    for svc, utype, actual, limit_amt, unit, pct, fc in free_tier:
        db.add(
            FreeTierUsage(
                sync_run_id=sync_run.id,
                service=svc,
                usage_type=utype,
                actual_usage=actual,
                limit_amount=limit_amt,
                unit=unit,
                percent_used=pct,
                forecasted_usage=fc,
            )
        )
    for r in resources:
        db.add(ResourceInventory(sync_run_id=sync_run.id, **r))
    for opt in optimizations:
        db.add(RecommendationRecord(sync_run_id=sync_run.id, executed=False, **opt))
    for alt in alerts:
        db.add(
            AlertRecord(
                sync_run_id=sync_run.id,
                is_acknowledged=False,
                created_at=now,
                **alt,
            )
        )

    db.commit()
    db.refresh(sync_run)
    return sync_run
