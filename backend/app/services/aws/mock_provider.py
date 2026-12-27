from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.db.models import (
    AlertRecord,
    CostSnapshot,
    FreeTierUsage,
    RecommendationRecord,
    ResourceInventory,
    SyncRun,
)

MOCK_DATA = {
    "safe": {
        "estimated_monthly_spend_usd": 0.0,
        "previous_month_spend_usd": 0.0,
        "daily_costs": [
            ("Dec 21", 0.0),
            ("Dec 22", 0.0),
            ("Dec 23", 0.0),
            ("Dec 24", 0.0),
            ("Dec 25", 0.0),
            ("Dec 26", 0.0),
            ("Dec 27", 0.0),
        ],
        "service_costs": [
            ("EC2 - Other (EBS)", 0.0, 0.0),
            ("Amazon S3", 0.0, 0.0),
        ],
        "free_tier": [
            ("Amazon EC2", "t2.micro / t3.micro Linux hrs", 112.0, 750.0, "hrs", 14.9, 145.0),
            ("Amazon EBS", "General Purpose SSD (gp2/gp3)", 8.0, 30.0, "GB-mo", 26.7, 8.0),
            ("Amazon S3", "Standard Storage", 0.4, 5.0, "GB", 8.0, 0.5),
        ],
        "resources": [
            (
                "i-0a1b2c3d4e5f00001",
                "learning-sandbox-ec2",
                "EC2",
                "us-east-1",
                "stopped",
                "LOW",
                0.0,
                "Instance is stopped (no compute charge), but its attached 8 GB EBS volume still counts toward your 30 GB Free Tier limit.",
                {"InstanceType": "t2.micro", "LaunchTime": "2026-12-10"},
            ),
            (
                "vol-0a1b2c3d4e5f00001",
                "learning-sandbox-root",
                "EBS",
                "us-east-1",
                "in-use",
                "LOW",
                0.0,
                "8 GB gp3 volume covered by the 30 GB/month Free Tier allowance.",
                {"Size": "8 GiB", "Type": "gp3"},
            ),
        ],
        "optimizations": [
            (
                "opt-safe-1",
                "i-0a1b2c3d4e5f00001",
                "EC2",
                "us-east-1",
                "Stopped EC2 instance still holds an 8 GB EBS volume",
                "Currently $0.00 under the 30 GB Free Tier, but if your 12-month Free Tier expires or you add more volumes, EBS will bill ~$0.08/GB-month.",
                "If you no longer need this sandbox, terminate the instance and verify the EBS volume is deleted.",
                0.0,
                "REVIEW_MANUAL",
                False,
            ),
        ],
        "alerts": [
            (
                "alt-safe-1",
                "FREE_TIER_INFO",
                "INFO",
                "Stopped EC2 instance retains EBS storage",
                "learning-sandbox-ec2 (us-east-1) is stopped, using 8 GB of your 30 GB Free Tier EBS allowance.",
                "i-0a1b2c3d4e5f00001",
            ),
        ],
    },
    "risk": {
        "estimated_monthly_spend_usd": 14.82,
        "previous_month_spend_usd": 0.0,
        "daily_costs": [
            ("Dec 21", 0.0),
            ("Dec 22", 0.45),
            ("Dec 23", 1.85),
            ("Dec 24", 2.95),
            ("Dec 25", 3.12),
            ("Dec 26", 3.25),
            ("Dec 27", 3.20),
        ],
        "service_costs": [
            ("Amazon EC2 (t3.medium)", 8.64, 58.3),
            ("VPC (NAT Gateway)", 5.40, 36.4),
            ("EC2 - Elastic IP (Unattached)", 0.78, 5.3),
        ],
        "free_tier": [
            ("Amazon EC2", "t2.micro / t3.micro Linux hrs", 630.0, 750.0, "hrs", 84.0, 745.0),
            ("Amazon EBS", "General Purpose SSD (gp2/gp3)", 24.0, 30.0, "GB-mo", 80.0, 24.0),
            ("Amazon S3", "Standard Storage", 1.2, 5.0, "GB", 24.0, 1.4),
        ],
        "resources": [
            (
                "i-09998887776665554",
                "forgotten-test-server",
                "EC2",
                "us-west-2",
                "running",
                "HIGH",
                30.37,
                "t3.medium is NOT Free Tier eligible (~$0.0416/hr) and is running in us-west-2.",
                {"InstanceType": "t3.medium", "LaunchTime": "2026-12-22"},
            ),
            (
                "nat-0abc123def4567890",
                "dev-vpc-nat-gw",
                "NAT_GATEWAY",
                "us-east-1",
                "available",
                "HIGH",
                32.40,
                "NAT Gateways are NEVER included in AWS Free Tier (~$0.045/hr + data processing even when idle).",
                {"VpcId": "vpc-01234567", "ConnectivityType": "public"},
            ),
            (
                "eipalloc-0fedcba9876543210",
                "unused-static-ip",
                "EIP",
                "us-east-1",
                "unattached",
                "MEDIUM",
                3.60,
                "Unattached Elastic IPs are billed at ~$0.005/hr (~$3.60/month).",
                {"PublicIp": "54.210.xx.xx", "AssociationId": "none"},
            ),
        ],
        "optimizations": [
            (
                "opt-risk-1",
                "i-09998887776665554",
                "EC2",
                "us-west-2",
                "Stop non-Free-Tier EC2 instance (t3.medium) in us-west-2",
                "t3.medium is outside AWS Free Tier and costs ~$30.37/month while running.",
                "Stop the instance after confirming no active workload.",
                30.37,
                "STOP_EC2",
                True,
            ),
            (
                "opt-risk-2",
                "nat-0abc123def4567890",
                "NAT_GATEWAY",
                "us-east-1",
                "Delete idle NAT Gateway in us-east-1",
                "NAT Gateways have no Free Tier and cost ~$32.40/month minimum.",
                "Delete the NAT Gateway in AWS VPC Console if not required for private subnet egress.",
                32.40,
                "REVIEW_MANUAL",
                False,
            ),
            (
                "opt-risk-3",
                "eipalloc-0fedcba9876543210",
                "EIP",
                "us-east-1",
                "Release unattached Elastic IP",
                "Unattached Elastic IPs incur ~$3.60/month.",
                "Release the Elastic IP address.",
                3.60,
                "RELEASE_EIP",
                True,
            ),
        ],
        "alerts": [
            (
                "alt-risk-1",
                "COST_GT_ZERO",
                "CRITICAL",
                "AWS estimated spend exceeded $0.00 ($14.82 MTD)",
                "Charges are accruing from EC2 (t3.medium), NAT Gateway, and an unattached Elastic IP.",
                None,
            ),
            (
                "alt-risk-2",
                "UNEXPECTED_EC2",
                "CRITICAL",
                "Running non-Free-Tier EC2 detected in us-west-2",
                "forgotten-test-server (i-09998887776665554, t3.medium) is running outside your primary region.",
                "i-09998887776665554",
            ),
            (
                "alt-risk-3",
                "FREE_TIER_WARNING",
                "WARNING",
                "EC2 Free Tier usage at 84% (630 / 750 hrs)",
                "At the current rate, EC2 Free Tier hours may approach the 750-hour monthly limit.",
                None,
            ),
        ],
    },
}


def run_mock_sync(db: Session, scenario: str = "safe") -> SyncRun:
    """Persist a mock AWS sync snapshot into SQLite."""
    payload = MOCK_DATA.get(scenario, MOCK_DATA["safe"])
    now = datetime.now(timezone.utc)

    # Clear previous alerts & recommendations so IDs stay clean per latest sync
    db.query(AlertRecord).delete()
    db.query(RecommendationRecord).delete()

    sync_run = SyncRun(
        mode="mock",
        scenario=scenario,
        status="success",
        account_id_masked="1234-****-9012",
        estimated_monthly_spend_usd=payload["estimated_monthly_spend_usd"],
        previous_month_spend_usd=payload["previous_month_spend_usd"],
        started_at=now,
        finished_at=now,
    )
    db.add(sync_run)
    db.flush()

    for label, amount in payload["daily_costs"]:
        db.add(
            CostSnapshot(
                sync_run_id=sync_run.id,
                granularity="DAILY",
                label=label,
                amount_usd=amount,
                percent_of_total=0.0,
            )
        )

    for service, amount, pct in payload["service_costs"]:
        db.add(
            CostSnapshot(
                sync_run_id=sync_run.id,
                granularity="SERVICE",
                label=service,
                amount_usd=amount,
                percent_of_total=pct,
            )
        )

    for service, usage_type, actual, limit_amt, unit, pct, forecast in payload["free_tier"]:
        db.add(
            FreeTierUsage(
                sync_run_id=sync_run.id,
                service=service,
                usage_type=usage_type,
                actual_usage=actual,
                limit_amount=limit_amt,
                unit=unit,
                percent_used=pct,
                forecasted_usage=forecast,
            )
        )

    for res_id, name, rtype, region, state, risk, cost, why, details in payload["resources"]:
        db.add(
            ResourceInventory(
                sync_run_id=sync_run.id,
                resource_id=res_id,
                name=name,
                resource_type=rtype,
                region=region,
                state=state,
                billable_risk=risk,
                estimated_monthly_cost_usd=cost,
                why_billable=why,
                details_json=details,
            )
        )

    for rec_id, res_id, rtype, region, title, reason, action, savings, atype, safe in payload["optimizations"]:
        db.add(
            RecommendationRecord(
                id=rec_id,
                sync_run_id=sync_run.id,
                resource_id=res_id,
                resource_type=rtype,
                region=region,
                title=title,
                reason=reason,
                recommended_action=action,
                estimated_monthly_savings_usd=savings,
                action_type=atype,
                can_execute_safely=safe,
                executed=False,
            )
        )

    for alt_id, code, sev, title, msg, res_id in payload["alerts"]:
        db.add(
            AlertRecord(
                id=alt_id,
                sync_run_id=sync_run.id,
                rule_code=code,
                severity=sev,
                title=title,
                message=msg,
                resource_id=res_id,
                is_acknowledged=False,
                created_at=now,
            )
        )

    db.commit()
    db.refresh(sync_run)
    return sync_run
