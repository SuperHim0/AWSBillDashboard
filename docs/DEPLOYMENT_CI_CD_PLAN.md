# Deployment, Docker, Terraform & CI/CD Plan

This document explains how to run the **AWS Billing & Cloud Monitoring Dashboard** with Docker locally or on a server, and how to automate testing and deployment using **GitHub Actions** and **Terraform**.

---

## 1. Cost Review (Read Before Deploying to AWS)

| Component | Local Docker | AWS EC2 Server (Terraform) |
| :--- | :--- | :--- |
| **Compute** | **\$0.00/mo** (your PC) | `t2.micro` / `t3.micro`: 750 hrs/mo Free Tier for **first 12 months only**; after that **~\$7.50–\$8.50/mo**. |
| **Storage (EBS)** | **\$0.00/mo** (local volume) | 20 GB `gp3`: covered by 30 GB Free Tier (first 12 months); after that **~\$1.60/mo**. |
| **Data Transfer Out** | **\$0.00/mo** | First 100 GB/mo free; \$0.09/GB thereafter. |
| **GitHub Actions CI** | **\$0.00** (public repos) | Free for public repos; 2,000 mins/mo free on private repos. |

> **Recommendation:** Keep running locally (`.\start-local.ps1` or `docker compose up --build`) unless you specifically need 24/7 remote access.

---

## 2. Local Docker Compose Usage (\$0.00 Cost)

1. Make sure `backend/.env` exists (copy from `backend/.env.example`).
2. Build and start both containers:
   ```powershell
   docker compose up --build
   ```
3. Open **http://localhost:5173** (Backend API at **http://localhost:8000/docs**).
4. Stop containers:
   ```powershell
   docker compose down
   ```

---

## 3. Infrastructure Provisioning with Terraform (`infra/`)

> **Important:** Terraform files in `infra/` are templates only and have **not** been applied.

1. Install Terraform (`>= 1.6.0`).
2. Create `infra/terraform.tfvars` (do **not** commit if it contains personal IPs):
   ```hcl
   aws_region        = "us-east-1"
   instance_type     = "t2.micro"
   ami_id            = "ami-xxxxxxxxxxxxxxxxx" # Ubuntu 24.04 LTS
   key_name          = "your-ec2-keypair"
   allowed_ssh_cidr  = "YOUR.PUBLIC.IP/32"
   allowed_http_cidr = "YOUR.PUBLIC.IP/32"
   ```
3. Preview changes before creating anything:
   ```powershell
   cd infra
   terraform init
   terraform plan
   ```
4. Apply only after reviewing the plan:
   ```powershell
   terraform apply
   ```
5. On the EC2 server, install Docker & Docker Compose, attach an **IAM Instance Profile** using `docs/IAM_READONLY_POLICY.json` (so no static keys are stored on the server!), and run `docker compose up -d --build`.

---

## 4. GitHub Actions CI/CD Pipeline

### Continuous Integration (Already Configured)
`.github/workflows/ci.yml` automatically runs on every push/PR to `main`:
1. **`backend-test`**: Installs Python 3.12 dependencies and runs `pytest -v` (15 tests including `moto` & security checks).
2. **`frontend-test`**: Installs Node 22 dependencies and runs `npm run build` + `npm test`.
3. **`docker-build`**: Verifies both Docker images build cleanly via `docker compose build`.

### Continuous Deployment (Optional Add-On)
If you provision a server with Terraform and want automatic deploys on push to `main`:
1. Add GitHub Repository Secrets (**Settings → Secrets and variables → Actions**):
   - `SERVER_HOST`: EC2 public IP
   - `SERVER_USER`: `ubuntu`
   - `SERVER_SSH_KEY`: Private SSH key
2. Add a `deploy` job in `.github/workflows/ci.yml` (`needs: [docker-build]`) that SSHes into the server, runs `git pull`, and executes `docker compose up -d --build`.
3. **Never** store AWS credentials in GitHub Actions if deploying to EC2—use an **IAM Instance Role** attached to the EC2 instance instead.
