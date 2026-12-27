from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import SyncRun


def is_cost_explorer_cache_fresh(
    db: Session,
    cache_hours: int | None = None,
) -> bool:
    """Return True if a recent live AWS sync is within the Cost Explorer cache window."""
    hours = cache_hours if cache_hours is not None else settings.cost_explorer_cache_hours
    latest = (
        db.query(SyncRun)
        .filter(SyncRun.mode == "aws", SyncRun.status == "success")
        .order_by(desc(SyncRun.id))
        .first()
    )
    if latest is None or latest.finished_at is None:
        return False

    finished = latest.finished_at
    if finished.tzinfo is None:
        finished = finished.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - finished < timedelta(hours=hours)


def _month_bounds(ref: date) -> tuple[date, date, date, date]:
    """Return (curr_start, curr_end_excl, prev_start, prev_end_excl) for Cost Explorer."""
    curr_start = ref.replace(day=1)
    curr_end_excl = ref + timedelta(days=1)
    prev_end_excl = curr_start
    prev_start = (curr_start - timedelta(days=1)).replace(day=1)
    return curr_start, curr_end_excl, prev_start, prev_end_excl


def fetch_cost_explorer_data(
    session: boto3.Session,
    today: date | None = None,
) -> dict[str, Any]:
    """Fetch MTD daily costs, service breakdown, and previous month total from Cost Explorer."""
    ref = today or datetime.now(timezone.utc).date()
    curr_start, curr_end_excl, prev_start, prev_end_excl = _month_bounds(ref)
    ce = session.client("ce", region_name="us-east-1")

    # 1. Daily costs for current month
    daily_resp = ce.get_cost_and_usage(
        TimePeriod={"Start": curr_start.isoformat(), "End": curr_end_excl.isoformat()},
        Granularity="DAILY",
        Metrics=["UnblendedCost"],
    )
    daily_costs: list[tuple[str, float]] = []
    mtd_total = 0.0
    for item in daily_resp.get("ResultsByTime", []):
        amt = float(item.get("Total", {}).get("UnblendedCost", {}).get("Amount", 0.0))
        mtd_total += amt
        label = item["TimePeriod"]["Start"]
        daily_costs.append((label, round(amt, 4)))

    # 2. Service breakdown for current month
    svc_resp = ce.get_cost_and_usage(
        TimePeriod={"Start": curr_start.isoformat(), "End": curr_end_excl.isoformat()},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
    )
    svc_totals: dict[str, float] = defaultdict(float)
    for item in svc_resp.get("ResultsByTime", []):
        for group in item.get("Groups", []):
            name = group["Keys"][0]
            amt = float(group["Metrics"]["UnblendedCost"]["Amount"])
            svc_totals[name] += amt

    service_costs: list[tuple[str, float, float]] = []
    for name, amt in sorted(svc_totals.items(), key=lambda kv: kv[1], reverse=True):
        pct = (amt / mtd_total * 100.0) if mtd_total > 0 else 0.0
        service_costs.append((name, round(amt, 4), round(pct, 1)))

    # 3. Previous month total
    prev_resp = ce.get_cost_and_usage(
        TimePeriod={"Start": prev_start.isoformat(), "End": prev_end_excl.isoformat()},
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
    )
    prev_total = sum(
        float(item.get("Total", {}).get("UnblendedCost", {}).get("Amount", 0.0))
        for item in prev_resp.get("ResultsByTime", [])
    )

    return {
        "estimated_monthly_spend_usd": round(mtd_total, 2),
        "previous_month_spend_usd": round(prev_total, 2),
        "daily_costs": daily_costs,
        "service_costs": service_costs,
    }


def fetch_free_tier_usage(
    session: boto3.Session,
) -> list[tuple[str, str, float, float, str, float, float]]:
    """Fetch AWS Free Tier usage items (gracefully returns empty list if unsupported)."""
    try:
        client = session.client("freetier", region_name="us-east-1")
        resp = client.get_free_tier_usage()
    except (ClientError, BotoCoreError):
        return []

    items: list[tuple[str, str, float, float, str, float, float]] = []
    for entry in resp.get("freeTierUsages", []):
        actual = float(entry.get("actualUsageAmount", 0.0))
        limit_amt = float(entry.get("limit", 0.0))
        forecast = float(entry.get("forecastedUsageAmount", 0.0))
        pct = (actual / limit_amt * 100.0) if limit_amt > 0 else 0.0
        items.append(
            (
                str(entry.get("service", "Unknown")),
                str(entry.get("usageType", "")),
                round(actual, 2),
                round(limit_amt, 2),
                str(entry.get("unit", "")),
                round(pct, 1),
                round(forecast, 2),
            )
        )
    return items
