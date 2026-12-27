# AWS IAM & Secure Local Connection Guide

> **Security Rule:** Never use your AWS Root user credentials, never attach `AdministratorAccess`, and never paste AWS keys into frontend code, `localStorage`, or GitHub.

## 1. Permissions Explained (Least-Privilege Read-Only)

Our policy in [IAM_READONLY_POLICY.json](./IAM_READONLY_POLICY.json) grants **read-only** visibility:

- `sts:GetCallerIdentity` — Confirms which AWS account and IAM identity is connected. Free to call.
- `ce:GetCostAndUsage`, `ce:GetCostForecast`, `ce:GetAnomalies` — Reads Cost Explorer daily/monthly spend and anomaly data. *(Note: Cost Explorer API charges \$0.01 per request; our backend caches results locally).*
- `freetier:GetFreeTierUsage` — Reads AWS Free Tier usage and remaining monthly allowances. Free to call.
- `budgets:ViewBudget` — Reads existing AWS Budgets (read-only).
- `ec2:DescribeRegions`, `ec2:DescribeInstances`, `ec2:DescribeVolumes`, `ec2:DescribeAddresses`, `ec2:DescribeNatGateways`, `ec2:DescribeSnapshots` — Lists EC2 instances, EBS volumes/snapshots, Elastic IPs, and NAT Gateways across regions. Free read-only API calls.
- `rds:DescribeDBInstances` — Lists RDS databases across regions. Free read-only API call.
- `elasticloadbalancing:DescribeLoadBalancers` — Lists Classic, Application, and Network Load Balancers. Free read-only API call.
- `cloudwatch:GetMetricStatistics` — Checks basic resource utilization (e.g., idle CPU). Free Tier includes 1,000,000 requests/month.

## 2. Create the IAM Policy & User (or Role) in AWS Console

1. Sign in to the AWS Console as an IAM admin (not root if possible) and open **IAM → Policies → Create policy**.
2. Switch to **JSON**, paste the contents of `docs/IAM_READONLY_POLICY.json`, and name it `AWSBillDashboardReadOnly`.
3. Create a dedicated IAM User (e.g. `aws-bill-monitor-readonly`) or an IAM Role (if using AWS IAM Identity Center / STS temporary credentials).
4. Attach **only** `AWSBillDashboardReadOnly`.

## 3. Configure Local Credentials Safely

Store credentials in your local AWS CLI profile (`~/.aws/credentials`), **not** in this repository:

```powershell
aws configure --profile aws-bill-monitor-readonly
```

Then in a local `.env` file (which is gitignored):

```env
APP_MODE=aws
AWS_PROFILE=aws-bill-monitor-readonly
AWS_DEFAULT_REGION=us-east-1
```
