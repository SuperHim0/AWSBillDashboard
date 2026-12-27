from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

FREE_TIER_EC2_TYPES = {"t2.micro", "t3.micro", "t4g.micro"}


def _tag_name(tags: list[dict[str, str]] | None, fallback: str) -> str:
    for t in tags or []:
        if t.get("Key") == "Name" and t.get("Value"):
            return t["Value"]
    return fallback


def get_enabled_regions(session: boto3.Session) -> list[str]:
    """Return all enabled AWS regions for this account."""
    ec2 = session.client("ec2", region_name="us-east-1")
    resp = ec2.describe_regions(AllRegions=False)
    return [r["RegionName"] for r in resp.get("Regions", []) if "RegionName" in r]


def scan_region_resources(
    session: boto3.Session,
    region: str,
) -> list[dict[str, Any]]:
    """Scan EC2, EBS, EIP, NAT Gateway, RDS, and ELBv2 in a single region."""
    items: list[dict[str, Any]] = []
    ec2 = session.client("ec2", region_name=region)

    # 1. EC2 Instances
    for res in ec2.describe_instances().get("Reservations", []):
        for inst in res.get("Instances", []):
            state = inst.get("State", {}).get("Name", "unknown")
            if state == "terminated":
                continue
            itype = inst.get("InstanceType", "unknown")
            is_free = itype in FREE_TIER_EC2_TYPES
            if state == "running" and not is_free:
                risk, cost = "HIGH", 30.0
                why = f"{itype} is NOT Free Tier eligible and is running in {region}."
            elif state == "running":
                risk, cost = "MEDIUM", 0.0
                why = f"Running {itype} consumes your 750 hrs/month Free Tier EC2 quota."
            else:
                risk, cost = "LOW", 0.0
                why = "Stopped EC2 incurs no compute charge, but attached EBS volumes still count."
            items.append(
                {
                    "resource_id": inst["InstanceId"],
                    "name": _tag_name(inst.get("Tags"), inst["InstanceId"]),
                    "resource_type": "EC2",
                    "region": region,
                    "state": state,
                    "billable_risk": risk,
                    "estimated_monthly_cost_usd": cost,
                    "why_billable": why,
                    "details_json": {"InstanceType": itype},
                }
            )

    # 2. EBS Volumes
    for vol in ec2.describe_volumes().get("Volumes", []):
        size = int(vol.get("Size", 0))
        state = vol.get("State", "unknown")
        unattached = state == "available"
        cost = round(size * 0.08, 2) if unattached or size > 30 else 0.0
        items.append(
            {
                "resource_id": vol["VolumeId"],
                "name": _tag_name(vol.get("Tags"), vol["VolumeId"]),
                "resource_type": "EBS",
                "region": region,
                "state": state,
                "billable_risk": "MEDIUM" if unattached else "LOW",
                "estimated_monthly_cost_usd": cost,
                "why_billable": (
                    f"Unattached {size} GiB EBS volume bills monthly even without an EC2 instance."
                    if unattached
                    else f"{size} GiB EBS volume counts toward the 30 GB Free Tier limit."
                ),
                "details_json": {"Size": f"{size} GiB", "Type": vol.get("VolumeType", "")},
            }
        )

    # 3. Elastic IPs
    for addr in ec2.describe_addresses().get("Addresses", []):
        alloc_id = addr.get("AllocationId") or addr.get("PublicIp", "eip")
        unattached = not addr.get("AssociationId")
        items.append(
            {
                "resource_id": alloc_id,
                "name": _tag_name(addr.get("Tags"), addr.get("PublicIp", alloc_id)),
                "resource_type": "EIP",
                "region": region,
                "state": "unattached" if unattached else "associated",
                "billable_risk": "MEDIUM" if unattached else "LOW",
                "estimated_monthly_cost_usd": 3.60 if unattached else 0.0,
                "why_billable": (
                    "Unattached Elastic IPs bill ~$0.005/hr (~$3.60/month)."
                    if unattached
                    else "Attached Elastic IP (verify the instance is running to stay free)."
                ),
                "details_json": {"PublicIp": addr.get("PublicIp", "")},
            }
        )

    # 4. NAT Gateways (Never Free Tier)
    for nat in ec2.describe_nat_gateways().get("NatGateways", []):
        state = nat.get("State", "unknown")
        if state == "deleted":
            continue
        items.append(
            {
                "resource_id": nat["NatGatewayId"],
                "name": _tag_name(nat.get("Tags"), nat["NatGatewayId"]),
                "resource_type": "NAT_GATEWAY",
                "region": region,
                "state": state,
                "billable_risk": "HIGH",
                "estimated_monthly_cost_usd": 32.40,
                "why_billable": "NAT Gateways are NEVER Free Tier (~$0.045/hr + data processing).",
                "details_json": {"VpcId": nat.get("VpcId", "")},
            }
        )

    # 5. RDS Instances
    try:
        rds = session.client("rds", region_name=region)
        for db in rds.describe_db_instances().get("DBInstances", []):
            db_class = db.get("DBInstanceClass", "")
            is_free = db_class in {"db.t3.micro", "db.t4g.micro"}
            items.append(
                {
                    "resource_id": db["DBInstanceIdentifier"],
                    "name": db["DBInstanceIdentifier"],
                    "resource_type": "RDS",
                    "region": region,
                    "state": db.get("DBInstanceStatus", "unknown"),
                    "billable_risk": "MEDIUM" if is_free else "HIGH",
                    "estimated_monthly_cost_usd": 0.0 if is_free else 25.0,
                    "why_billable": (
                        f"RDS {db_class} counts toward 750 hrs/mo Free Tier (first 12 months only)."
                        if is_free
                        else f"RDS {db_class} is outside Free Tier and bills hourly."
                    ),
                    "details_json": {"Class": db_class, "Engine": db.get("Engine", "")},
                }
            )
    except (ClientError, BotoCoreError):
        pass

    # 6. Application / Network Load Balancers
    try:
        elbv2 = session.client("elbv2", region_name=region)
        for lb in elbv2.describe_load_balancers().get("LoadBalancers", []):
            items.append(
                {
                    "resource_id": lb["LoadBalancerName"],
                    "name": lb["LoadBalancerName"],
                    "resource_type": "LOAD_BALANCER",
                    "region": region,
                    "state": lb.get("State", {}).get("Code", "active"),
                    "billable_risk": "HIGH",
                    "estimated_monthly_cost_usd": 16.20,
                    "why_billable": "Load Balancers bill hourly + LCU usage (~$16+/month after Free Tier).",
                    "details_json": {"Type": lb.get("Type", "")},
                }
            )
    except (ClientError, BotoCoreError):
        pass

    return items


def scan_all_regions(
    session: boto3.Session,
    regions: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Scan all enabled regions sequentially."""
    # ponytail: sequential region scan; parallelize with ThreadPoolExecutor if >10 regions are slow
    target_regions = regions or get_enabled_regions(session)
    all_items: list[dict[str, Any]] = []
    for region in target_regions:
        try:
            all_items.extend(scan_region_resources(session, region))
        except (ClientError, BotoCoreError):
            continue
    return all_items
