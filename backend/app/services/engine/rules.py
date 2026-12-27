from typing import Any


def evaluate_optimizations(resources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Generate safe cost-reduction recommendations from scanned AWS resources."""
    recs: list[dict[str, Any]] = []
    for r in resources:
        rtype = r["resource_type"]
        rid = r["resource_id"]
        region = r["region"]
        state = r["state"]
        cost = float(r.get("estimated_monthly_cost_usd", 0.0))

        if rtype == "EC2" and state == "running" and r["billable_risk"] == "HIGH":
            recs.append(
                {
                    "id": f"opt-ec2-{rid}",
                    "resource_id": rid,
                    "resource_type": rtype,
                    "region": region,
                    "title": f"Stop non-Free-Tier EC2 instance ({r['name']}) in {region}",
                    "reason": r["why_billable"],
                    "recommended_action": "Stop the instance after confirming no active workload.",
                    "estimated_monthly_savings_usd": cost,
                    "action_type": "STOP_EC2",
                    "can_execute_safely": True,
                }
            )
        elif rtype == "EIP" and state == "unattached":
            recs.append(
                {
                    "id": f"opt-eip-{rid}",
                    "resource_id": rid,
                    "resource_type": rtype,
                    "region": region,
                    "title": f"Release unattached Elastic IP ({r['name']}) in {region}",
                    "reason": r["why_billable"],
                    "recommended_action": "Release the unattached Elastic IP address.",
                    "estimated_monthly_savings_usd": cost,
                    "action_type": "RELEASE_EIP",
                    "can_execute_safely": True,
                }
            )
        elif rtype == "EBS" and state == "available":
            recs.append(
                {
                    "id": f"opt-ebs-{rid}",
                    "resource_id": rid,
                    "resource_type": rtype,
                    "region": region,
                    "title": f"Review unattached EBS volume ({r['name']}) in {region}",
                    "reason": r["why_billable"],
                    "recommended_action": "Snapshot if needed, then delete the unattached EBS volume.",
                    "estimated_monthly_savings_usd": cost,
                    "action_type": "DELETE_VOLUME",
                    "can_execute_safely": False,
                }
            )
        elif rtype in ("NAT_GATEWAY", "LOAD_BALANCER"):
            recs.append(
                {
                    "id": f"opt-{rtype.lower()}-{rid}",
                    "resource_id": rid,
                    "resource_type": rtype,
                    "region": region,
                    "title": f"Review {rtype.replace('_', ' ')} ({r['name']}) in {region}",
                    "reason": r["why_billable"],
                    "recommended_action": "Delete in AWS Console if not actively required.",
                    "estimated_monthly_savings_usd": cost,
                    "action_type": "REVIEW_MANUAL",
                    "can_execute_safely": False,
                }
            )
    return recs


def evaluate_alerts(
    estimated_monthly_spend_usd: float,
    resources: list[dict[str, Any]],
    free_tier: list[tuple[str, str, float, float, str, float, float]],
    warning_pct: float = 80.0,
    critical_pct: float = 95.0,
    sync_error: str | None = None,
) -> list[dict[str, Any]]:
    """Evaluate billing, resource, Free Tier, and sync-health alert rules."""
    alerts: list[dict[str, Any]] = []

    if sync_error:
        alerts.append(
            {
                "id": "alt-sync-failure",
                "rule_code": "SYNC_FAILURE",
                "severity": "CRITICAL",
                "title": "AWS monitoring synchronization failed",
                "message": sync_error,
                "resource_id": None,
            }
        )

    if estimated_monthly_spend_usd > 0.0:
        alerts.append(
            {
                "id": "alt-cost-gt-zero",
                "rule_code": "COST_GT_ZERO",
                "severity": "CRITICAL",
                "title": f"AWS estimated spend exceeded $0.00 (${estimated_monthly_spend_usd:.2f} MTD)",
                "message": "Review Service Breakdown and active billable resources immediately.",
                "resource_id": None,
            }
        )

    for r in resources:
        if r["resource_type"] == "EC2" and r["state"] == "running":
            alerts.append(
                {
                    "id": f"alt-ec2-{r['resource_id']}",
                    "rule_code": "UNEXPECTED_EC2",
                    "severity": "CRITICAL" if r["billable_risk"] == "HIGH" else "WARNING",
                    "title": f"Running EC2 detected in {r['region']} ({r['name']})",
                    "message": r["why_billable"],
                    "resource_id": r["resource_id"],
                }
            )
        elif r["billable_risk"] == "HIGH" or (
            r["resource_type"] in ("NAT_GATEWAY", "LOAD_BALANCER", "EIP")
            and r["estimated_monthly_cost_usd"] > 0
        ):
            alerts.append(
                {
                    "id": f"alt-res-{r['resource_id']}",
                    "rule_code": "NEW_BILLABLE_RESOURCE",
                    "severity": "WARNING" if r["billable_risk"] == "MEDIUM" else "CRITICAL",
                    "title": f"Billable {r['resource_type']} detected in {r['region']}",
                    "message": r["why_billable"],
                    "resource_id": r["resource_id"],
                }
            )

    for svc, _utype, actual, limit_amt, unit, pct, _fc in free_tier:
        if pct >= warning_pct:
            sev = "CRITICAL" if pct >= critical_pct else "WARNING"
            alerts.append(
                {
                    "id": f"alt-ft-{svc.lower().replace(' ', '-')}",
                    "rule_code": "FREE_TIER_WARNING",
                    "severity": sev,
                    "title": f"{svc} Free Tier usage at {pct:.1f}% ({actual} / {limit_amt} {unit})",
                    "message": f"Approaching monthly Free Tier limit for {svc}.",
                    "resource_id": None,
                }
            )

    return alerts
