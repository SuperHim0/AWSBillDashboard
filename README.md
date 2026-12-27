# AWS Billing & Cloud Monitoring Dashboard

Local-first FinOps & AWS Free Tier monitoring application designed to detect potentially billable AWS resources, track Free Tier usage, and help prevent unexpected AWS bills.

> **Important:** Neither this dashboard, AWS Free Tier, nor AWS Budgets can guarantee a \$0.00 bill or act as a hard spending cap. **Zero Unexpected Bill Safety Mode** is an early-warning monitoring guardrail.

---

## Features

- **Zero Unexpected Bill Safety Mode:** Highlights any estimated spend > \$0.00, high-risk resources, Free Tier limits, and stale sync health.
- **Dashboard Overview:** Monthly estimated spend vs. previous month, 7-day daily cost chart, service breakdown, Free Tier allowances, and recent alerts.
- **Multi-Region Resource Inventory:** Scans EC2, EBS, Elastic IPs, RDS, Load Balancers (`elbv2`), and NAT Gateways across enabled AWS regions with plain-English *"Why it may charge"* notes.
- **Cost Optimization Engine:** Flags non-Free-Tier EC2 instances, unattached Elastic IPs, unattached EBS volumes, and NAT Gateways, requiring explicit user confirmation before any action.
- **Alert Center:** Tracks `COST_GT_ZERO`, `UNEXPECTED_EC2`, `NEW_BILLABLE_RESOURCE`, `FREE_TIER_WARNING`, and `SYNC_FAILURE`.
- **Cost Explorer API Protection:** Caches Cost Explorer responses in SQLite (`COST_EXPLORER_CACHE_HOURS=6`) to avoid unnecessary \$0.01/request API fees.

---

## Quick Start (100% Local Mock Mode — \$0.00 AWS Cost)

Run both servers with one script from the repo root:

```powershell
.\start-local.ps1
```

Or manually:

```powershell
# Terminal 1: Backend
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Frontend
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Open **http://127.0.0.1:5173/** (API docs at **http://127.0.0.1:8000/docs**).

---

## Connecting Your Real AWS Account (Optional)

1. Follow [docs/CONNECT_AWS_ACCOUNT.md](./docs/CONNECT_AWS_ACCOUNT.md) and use [docs/IAM_READONLY_POLICY.json](./docs/IAM_READONLY_POLICY.json) to create a **least-privilege read-only** IAM user or role.
2. **Where to put credentials (Security Rules):**
   - **Recommended (Best):** Configure a local AWS CLI profile (`aws configure --profile aws-bill-monitor-readonly`) so keys stay in `%USERPROFILE%\.aws\credentials` outside this repo, then set `APP_MODE=aws` and `AWS_PROFILE=aws-bill-monitor-readonly` in your gitignored `backend/.env`.
   - **Fallback (No AWS CLI):** Put `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` **only** in your gitignored `backend/.env` (with `AWS_PROFILE` commented out).
   - **Never:** Do **not** put real keys in `.env.example`, `frontend/.env`, `localStorage`, or any UI input field.
3. Copy the environment templates before running:
   - `Copy-Item backend\.env.example backend\.env`
   - `Copy-Item frontend\.env.example frontend\.env`

---

## Running Tests

```powershell
# Backend (pytest + moto)
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend (TypeScript + Vite build + Vitest)
cd frontend
npm run build
npm test
```
