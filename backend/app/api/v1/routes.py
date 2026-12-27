from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.db.models import (
    ActionAuditLog,
    AlertRecord,
    CostSnapshot,
    FreeTierUsage,
    RecommendationRecord,
    ResourceInventory,
    SyncRun,
)
from app.schemas.monitoring import (
    ActionExecuteRequest,
    ActionExecuteResponse,
    AlertItem,
    AwsResource,
    DailyCostPoint,
    DashboardSummary,
    FreeTierItem,
    OptimizationRecommendation,
    ServiceCostItem,
    SyncRequest,
    SyncResponse,
)
from app.services.aws.live_sync import run_live_aws_sync
from app.services.aws.mock_provider import run_mock_sync
from app.services.aws.session import get_aws_connection_status

router = APIRouter(prefix="/api/v1", tags=["monitoring"])


@router.get("/aws/status")
def aws_status() -> dict[str, str | bool | None]:
    """Return current AWS connection mode and masked account identity."""
    return get_aws_connection_status()

SAFETY_NOTE = (
    "Safety Mode monitors Free Tier limits and billable resources. "
    "It is an early-warning guardrail, not a guaranteed AWS spending cap."
)


def _latest_sync(db: Session) -> SyncRun:
    sync = db.query(SyncRun).order_by(desc(SyncRun.id)).first()
    if sync is None:
        sync = run_mock_sync(db, scenario="safe")
    return sync


@router.post("/sync", response_model=SyncResponse)
def trigger_sync(
    body: SyncRequest | None = None,
    db: Session = Depends(get_db),
) -> SyncResponse:
    """Trigger a sync run (uses Mock Provider when APP_MODE=mock)."""
    scenario = body.scenario if body else "safe"
    if settings.app_mode == "mock":
        sync = run_mock_sync(db, scenario=scenario)
    else:
        try:
            sync = run_live_aws_sync(db)
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"AWS sync failed: {type(exc).__name__}",
            ) from exc

    return SyncResponse(
        syncRunId=sync.id,
        status=sync.status,
        mode=sync.mode,
        scenario=sync.scenario,
        finishedAt=sync.finished_at.isoformat(),
    )


@router.get("/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary(db: Session = Depends(get_db)) -> DashboardSummary:
    sync = _latest_sync(db)
    resources = (
        db.query(ResourceInventory)
        .filter(ResourceInventory.sync_run_id == sync.id)
        .all()
    )
    free_tier = (
        db.query(FreeTierUsage)
        .filter(FreeTierUsage.sync_run_id == sync.id)
        .all()
    )
    alerts = (
        db.query(AlertRecord)
        .filter(AlertRecord.sync_run_id == sync.id)
        .all()
    )

    active_ec2 = sum(
        1 for r in resources if r.resource_type == "EC2" and r.state == "running"
    )
    billable_count = sum(
        1
        for r in resources
        if r.billable_risk in ("MEDIUM", "HIGH") or r.estimated_monthly_cost_usd > 0
    )
    highest_ft = max((ft.percent_used for ft in free_tier), default=0.0)
    unacked = sum(1 for a in alerts if not a.is_acknowledged)
    sec_warnings = sum(1 for a in alerts if a.severity == "CRITICAL" and not a.is_acknowledged)

    if sync.estimated_monthly_spend_usd > settings.target_monthly_spend_usd:
        safety_level = "critical"
        headline = (
            f"Charges > $0.00 detected (${sync.estimated_monthly_spend_usd:.2f} MTD) "
            "— Action recommended"
        )
    elif billable_count > 0 or highest_ft >= settings.free_tier_warning_percent:
        safety_level = "warning"
        headline = "Potentially billable resource or high Free Tier usage detected"
    else:
        safety_level = "safe"
        headline = "All clear — $0.00 estimated spend and no high-risk resources"

    return DashboardSummary(
        accountIdMasked=sync.account_id_masked,
        connectionStatus="connected",
        mode="aws" if settings.app_mode == "aws" else "mock",
        safetyLevel=safety_level,
        safetyHeadline=headline,
        safetyNote=SAFETY_NOTE,
        estimatedMonthlySpendUsd=sync.estimated_monthly_spend_usd,
        previousMonthSpendUsd=sync.previous_month_spend_usd,
        targetMonthlySpendUsd=settings.target_monthly_spend_usd,
        activeEc2Count=active_ec2,
        potentiallyBillableCount=billable_count,
        highestFreeTierPercent=highest_ft,
        unacknowledgedAlertsCount=unacked,
        securityWarningsCount=sec_warnings,
        lastSyncAt=sync.finished_at.isoformat(),
        syncHealthy=sync.status == "success",
    )


@router.get("/billing/trends", response_model=list[DailyCostPoint])
def get_billing_trends(db: Session = Depends(get_db)) -> list[DailyCostPoint]:
    sync = _latest_sync(db)
    rows = (
        db.query(CostSnapshot)
        .filter(
            CostSnapshot.sync_run_id == sync.id,
            CostSnapshot.granularity == "DAILY",
        )
        .order_by(CostSnapshot.id)
        .all()
    )
    return [DailyCostPoint(date=r.label, amountUsd=r.amount_usd) for r in rows]


@router.get("/billing/services", response_model=list[ServiceCostItem])
def get_billing_services(db: Session = Depends(get_db)) -> list[ServiceCostItem]:
    sync = _latest_sync(db)
    rows = (
        db.query(CostSnapshot)
        .filter(
            CostSnapshot.sync_run_id == sync.id,
            CostSnapshot.granularity == "SERVICE",
        )
        .order_by(desc(CostSnapshot.amount_usd))
        .all()
    )
    return [
        ServiceCostItem(
            service=r.label,
            amountUsd=r.amount_usd,
            percentOfTotal=r.percent_of_total,
        )
        for r in rows
    ]


@router.get("/freetier", response_model=list[FreeTierItem])
def get_free_tier(db: Session = Depends(get_db)) -> list[FreeTierItem]:
    sync = _latest_sync(db)
    rows = (
        db.query(FreeTierUsage)
        .filter(FreeTierUsage.sync_run_id == sync.id)
        .all()
    )
    return [
        FreeTierItem(
            service=r.service,
            usageType=r.usage_type,
            actualUsage=r.actual_usage,
            limitAmount=r.limit_amount,
            unit=r.unit,
            percentUsed=r.percent_used,
            forecastedUsage=r.forecasted_usage,
        )
        for r in rows
    ]


@router.get("/resources", response_model=list[AwsResource])
def get_resources(
    region: str | None = Query(default=None),
    resource_type: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[AwsResource]:
    sync = _latest_sync(db)
    q = db.query(ResourceInventory).filter(
        ResourceInventory.sync_run_id == sync.id
    )
    if region and region != "ALL":
        q = q.filter(ResourceInventory.region == region)
    if resource_type and resource_type != "ALL":
        q = q.filter(ResourceInventory.resource_type == resource_type)

    return [
        AwsResource(
            id=r.resource_id,
            name=r.name,
            type=r.resource_type,
            region=r.region,
            state=r.state,
            billableRisk=r.billable_risk,
            estimatedMonthlyCostUsd=r.estimated_monthly_cost_usd,
            whyBillable=r.why_billable,
            details=r.details_json or {},
        )
        for r in q.all()
    ]


@router.get("/optimizations", response_model=list[OptimizationRecommendation])
def get_optimizations(
    db: Session = Depends(get_db),
) -> list[OptimizationRecommendation]:
    sync = _latest_sync(db)
    rows = (
        db.query(RecommendationRecord)
        .filter(RecommendationRecord.sync_run_id == sync.id)
        .all()
    )
    return [
        OptimizationRecommendation(
            id=r.id,
            resourceId=r.resource_id,
            resourceType=r.resource_type,
            region=r.region,
            title=r.title,
            reason=r.reason,
            recommendedAction=r.recommended_action,
            estimatedMonthlySavingsUsd=r.estimated_monthly_savings_usd,
            actionType=r.action_type,
            canExecuteSafely=r.can_execute_safely,
            executed=r.executed,
        )
        for r in rows
    ]


@router.get("/alerts", response_model=list[AlertItem])
def get_alerts(db: Session = Depends(get_db)) -> list[AlertItem]:
    sync = _latest_sync(db)
    rows = (
        db.query(AlertRecord)
        .filter(AlertRecord.sync_run_id == sync.id)
        .all()
    )
    return [
        AlertItem(
            id=r.id,
            ruleCode=r.rule_code,
            severity=r.severity,
            title=r.title,
            message=r.message,
            resourceId=r.resource_id,
            isAcknowledged=r.is_acknowledged,
            createdAt=r.created_at.isoformat(),
        )
        for r in rows
    ]


@router.post("/alerts/{alert_id}/ack", response_model=AlertItem)
def acknowledge_alert(alert_id: str, db: Session = Depends(get_db)) -> AlertItem:
    alert = db.query(AlertRecord).filter(AlertRecord.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_acknowledged = True
    db.commit()
    db.refresh(alert)
    return AlertItem(
        id=alert.id,
        ruleCode=alert.rule_code,
        severity=alert.severity,
        title=alert.title,
        message=alert.message,
        resourceId=alert.resource_id,
        isAcknowledged=alert.is_acknowledged,
        createdAt=alert.created_at.isoformat(),
    )


@router.post("/actions/execute", response_model=ActionExecuteResponse)
def execute_approved_action(
    body: ActionExecuteRequest,
    db: Session = Depends(get_db),
) -> ActionExecuteResponse:
    if not body.confirmed:
        raise HTTPException(
            status_code=400,
            detail="Explicit user confirmation (confirmed=true) is required before executing any resource action.",
        )

    rec = (
        db.query(RecommendationRecord)
        .filter(RecommendationRecord.id == body.recommendationId)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    if not rec.can_execute_safely:
        raise HTTPException(
            status_code=400,
            detail="This recommendation requires manual review in the AWS Console.",
        )

    rec.executed = True
    result_msg = (
        f"[MOCK] Approved {rec.action_type} recorded for {rec.resource_id} ({rec.region})."
    )
    db.add(
        ActionAuditLog(
            recommendation_id=rec.id,
            resource_id=rec.resource_id,
            action_type=rec.action_type,
            approved_by_user=True,
            result=result_msg,
        )
    )
    db.commit()

    return ActionExecuteResponse(
        recommendationId=rec.id,
        resourceId=rec.resource_id,
        actionType=rec.action_type,
        status="executed",
        message=result_msg,
    )
