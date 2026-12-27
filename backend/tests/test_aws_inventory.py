import boto3
from moto import mock_aws

from app.services.aws.inventory import scan_all_regions


@mock_aws
def test_scan_all_regions_detects_multi_region_resources(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SECURITY_TOKEN", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")

    session = boto3.Session(region_name="us-east-1")

    # Create an unattached Elastic IP in us-east-1
    ec2_east = session.client("ec2", region_name="us-east-1")
    ec2_east.allocate_address(Domain="vpc")

    # Create a running non-Free-Tier EC2 in us-west-2
    ec2_west = session.client("ec2", region_name="us-west-2")
    ec2_west.run_instances(
        ImageId="ami-12345678",
        MinCount=1,
        MaxCount=1,
        InstanceType="t3.medium",
    )

    items = scan_all_regions(session, regions=["us-east-1", "us-west-2"])
    types_by_region = {(i["region"], i["resource_type"]): i for i in items}

    assert ("us-east-1", "EIP") in types_by_region
    assert types_by_region[("us-east-1", "EIP")]["billable_risk"] == "MEDIUM"

    assert ("us-west-2", "EC2") in types_by_region
    assert types_by_region[("us-west-2", "EC2")]["billable_risk"] == "HIGH"
