# How to Connect Your AWS Account Safely

This guide walks you through connecting your real AWS account to the **AWS Billing & Cloud Monitoring Dashboard** using **least-privilege, read-only IAM permissions**.

> [!CAUTION]
> **Security Rules (Non-Negotiable):**
> - **Never** use your AWS Root account credentials.
> - **Never** attach `AdministratorAccess` or `PowerUserAccess`.
> - **Never** paste `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY` into frontend code, GitHub, or chat.
> - **Never** commit `.env` to Git (it is already in `.gitignore`).

---

## Step 1: Enable IAM Access to Billing Data (One-Time Root Setting)

By default, AWS blocks IAM users from viewing billing data unless enabled once:

1. Sign in to the AWS Management Console as the **Root user** (only for this one-time toggle).
2. Click your **Account Name** (top-right) → **Account**.
3. Scroll down to **IAM User and Role Access to Billing Information** → click **Edit**.
4. Check **Activate IAM Access** → click **Update**.
5. Sign out of the Root user.

---

## Step 2: Create the Least-Privilege Read-Only IAM Policy

1. Sign in to the AWS Console as an IAM Admin user.
2. Go to **IAM → Policies → Create policy**.
3. Switch to the **JSON** tab and paste the exact policy from [IAM_READONLY_POLICY.json](./IAM_READONLY_POLICY.json):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "VerifyIdentity",
      "Effect": "Allow",
      "Action": [
        "sts:GetCallerIdentity"
      ],
      "Resource": "*"
    },
    {
      "Sid": "ReadBillingAndFreeTier",
      "Effect": "Allow",
      "Action": [
        "ce:GetCostAndUsage",
        "ce:GetCostForecast",
        "ce:GetAnomalies",
        "freetier:GetFreeTierUsage",
        "budgets:ViewBudget"
      ],
      "Resource": "*"
    },
    {
      "Sid": "ReadMultiRegionResources",
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeRegions",
        "ec2:DescribeInstances",
        "ec2:DescribeVolumes",
        "ec2:DescribeAddresses",
        "ec2:DescribeNatGateways",
        "ec2:DescribeSnapshots",
        "rds:DescribeDBInstances",
        "elasticloadbalancing:DescribeLoadBalancers",
        "cloudwatch:GetMetricStatistics"
      ],
      "Resource": "*"
    }
  ]
}
```

4. Click **Next**, name the policy `AWSBillDashboardReadOnly`, and click **Create policy**.

### What Each Permission Does
| Permission | Purpose | Cost |
| :--- | :--- | :--- |
| `sts:GetCallerIdentity` | Verifies your AWS account ID (masked in UI) | Free |
| `ce:GetCostAndUsage`, `ce:GetCostForecast`, `ce:GetAnomalies` | Reads daily/monthly spend & service breakdown | **\$0.01/request** (cached 6h) |
| `freetier:GetFreeTierUsage` | Tracks Free Tier usage vs. limits | Free |
| `budgets:ViewBudget` | Reads existing AWS Budgets | Free |
| `ec2:Describe*` | Lists EC2, EBS, Elastic IPs, NAT Gateways across regions | Free |
| `rds:DescribeDBInstances` | Lists RDS databases across regions | Free |
| `elasticloadbalancing:DescribeLoadBalancers` | Lists ALB / NLB / CLB load balancers | Free |
| `cloudwatch:GetMetricStatistics` | Optional utilization checks | 1M requests/mo Free Tier |

---

## Step 3: Create a Dedicated IAM User & Access Key

1. In **IAM → Users → Create user**, enter username: `aws-bill-monitor-readonly`.
2. Leave **"Provide user access to the AWS Management Console"** unchecked. Click **Next**.
3. Select **Attach policies directly**, search for `AWSBillDashboardReadOnly`, check it, and click **Next → Create user**.
4. Open the new user → **Security credentials** tab → **Create access key**.
5. Choose **Command Line Interface (CLI)**, acknowledge the recommendation, and click **Create access key**.
6. Keep that tab open for Step 4 (you will only see the Secret Access Key once).

---

## Step 4: Store Credentials Locally via AWS CLI Profile

Store your credentials in your local Windows user profile (`%USERPROFILE%\.aws\credentials`), **outside** this project folder.

Run in PowerShell:

```powershell
aws configure --profile aws-bill-monitor-readonly
```

Enter when prompted:
- **AWS Access Key ID:** *(paste from Step 3)*
- **AWS Secret Access Key:** *(paste from Step 3)*
- **Default region name:** `us-east-1`
- **Default output format:** `json`

Verify it works:

```powershell
aws sts get-caller-identity --profile aws-bill-monitor-readonly
```

---

## Step 5: Switch the Dashboard to Live AWS Mode

1. Copy `.env.example` to `.env` in the project root (`c:\Users\Acer\Desktop\AWSBillDashboard\.env`):

```powershell
Copy-Item .env.example .env
```

2. Open `.env` and update these lines:

```env
APP_MODE=aws
AWS_PROFILE=aws-bill-monitor-readonly
AWS_DEFAULT_REGION=us-east-1
COST_EXPLORER_CACHE_HOURS=6
```

3. Start both servers using:

```powershell
.\start-local.ps1
```

4. Open **http://127.0.0.1:5173/** in your browser:
   - Top bar should show **`API Connected (AWS)`**.
   - Click **Sync Now** to pull your real AWS billing, Free Tier, and multi-region resource inventory.

---

## Step 6: Cost & Troubleshooting Notes

- **Cost Explorer API Fee:** AWS charges **\$0.01 per Cost Explorer API request** (not covered by Free Tier). Because our backend caches Cost Explorer results in SQLite for `COST_EXPLORER_CACHE_HOURS=6`, clicking Sync frequently won't spam paid requests.
- **`AccessDenied` on Cost Explorer / Billing:** Make sure you completed **Step 1** (Activate IAM Access to Billing Information as Root).
- **`ProfileNotFound`:** Double-check that `AWS_PROFILE` in `.env` matches the exact name used in `aws configure --profile ...`.
