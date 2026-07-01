# 🎮 Game Ops System — Multiplayer Game Event Backend

A cloud-native backend system for processing multiplayer match data with fair leaderboards, suspicious player detection, intelligent matchmaking, and full DevOps infrastructure.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        AWS EKS Cluster                      │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌───────────────┐ │
│  │   Frontend   │───▶│   Backend    │───▶│  PostgreSQL   │ │
│  │  React/Vite  │    │  FastAPI     │    │  (RDS)        │ │
│  │  Nginx       │    │  Python 3.12 │    └───────────────┘ │
│  └──────────────┘    │              │    ┌───────────────┐ │
│                      │              │───▶│    Redis      │ │
│                      └──────────────┘    │  (ElastiCache)│ │
│                                          └───────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  HPA (CPU 70% / Memory 75%) │ KEDA Scheduled Scaling   │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
           │                    │
    GitHub Actions          ArgoCD (GitOps)
    CI: lint→test→push      CD: sync manifests
```

---

## Features

| Feature | Implementation |
|---------|---------------|
| Fair Leaderboard | Redis Sorted Sets + composite score (score 50%, K/D 30%, deaths 10%, consistency 10%) |
| Regional Leaderboard | Per-region Redis Sorted Sets |
| Suspicious Detection | Rule-based: high SPM, godmode kills, short-match score, spikes, repeated offences |
| Risk Levels | Low / Medium / High (no auto-ban) |
| Matchmaking | MMR ± 200, same-region preference, ping < 100ms diff, device-aware |
| Match Simulator | 7 player profiles including 3 anomalous cheater profiles |
| Observability | `/health` `/ready` `/metrics` + structured JSON logs via structlog |
| Alerting | Slack webhook + email (SMTP/SES) |

---

## Project Structure

```
game-ops-system/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── api/routes/       # REST endpoints
│   │   ├── core/             # Config, logging
│   │   ├── db/               # SQLAlchemy + Redis client
│   │   ├── models/           # ORM models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic layer
│   │   └── utils/            # Metrics middleware, alerts
│   ├── tests/                # Pytest async tests
│   └── alembic/              # DB migrations
├── frontend/                 # React + Vite + Bootstrap
│   └── src/
│       ├── pages/            # Dashboard, Leaderboard, Suspicious, Matchmaking
│       ├── components/       # StatCard, RiskBadge, LoadingSpinner, ErrorAlert
│       └── services/         # Axios API client
├── k8s/
│   ├── base/                 # Namespace, Deployments, Services, Ingress, HPA
│   ├── overlays/dev|prod/    # Kustomize environment patches
│   └── monitoring/           # Metrics Server, KEDA scheduled scaling
├── terraform/
│   ├── modules/vpc|eks|rds|elasticache/
│   └── environments/dev|prod/
├── .github/workflows/        # CI (lint+test+push), CD (GitOps update), Terraform
├── gitops/apps/              # ArgoCD Application manifest
├── monitoring/
│   ├── loki/                 # Loki + Promtail centralized logging
│   └── alerts/               # Alertmanager rules (pod failures, CPU, memory)
└── docker-compose.yml        # Local dev: frontend + backend + postgres + redis
```

---

## Quick Start (Local)

### Prerequisites
- Docker Desktop
- Node 20+ (for frontend dev)
- Python 3.12+ (for backend dev)

### 1. Run with Docker Compose

```bash
# Clone the repo
cd game-ops-system

# Copy environment config
cp backend/.env.example backend/.env

# Start all services
docker compose up --build

# Access:
#   Frontend:  http://localhost:3000
#   Backend API: http://localhost:8000
#   Swagger UI:  http://localhost:8000/docs
```

### 2. Run Backend Locally

```bash
cd backend
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Requires PostgreSQL + Redis running (use docker compose up postgres redis)
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 3. Run Frontend Locally

```bash
cd frontend
npm install
npm run dev     # http://localhost:3000
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/submit-score` | Submit a match result |
| `GET`  | `/api/v1/leaderboard` | Global leaderboard (paginated) |
| `GET`  | `/api/v1/leaderboard/{region}` | Regional leaderboard (NA/EU/ASIA/SA/OCE/ME) |
| `GET`  | `/api/v1/flagged-players` | All flagged players with risk levels |
| `GET`  | `/api/v1/matchmaking` | Compute matchmaking groups |
| `POST` | `/api/v1/simulate-match` | Generate synthetic match data |
| `GET`  | `/health` | Liveness probe |
| `GET`  | `/ready` | Readiness probe (checks DB + Redis) |
| `GET`  | `/metrics` | App metrics (uptime, CPU, memory) |
| `GET`  | `/docs` | Swagger UI |

### Sample: Submit Score

```bash
curl -X POST http://localhost:8000/api/v1/submit-score \
  -H "Content-Type: application/json" \
  -d '{
    "player_id": "player_001",
    "match_id": "match_abc123",
    "region": "NA",
    "device": "PC",
    "ping": 45,
    "score": 3200,
    "kills": 18,
    "deaths": 4,
    "match_duration_seconds": 900
  }'
```

### Sample: Simulate Matches

```bash
curl -X POST http://localhost:8000/api/v1/simulate-match \
  -H "Content-Type: application/json" \
  -d '{"num_players": 50, "num_matches_per_player": 10, "regions": ["NA","EU","ASIA"]}'
```

---

## Running Tests

```bash
cd backend

# Install test deps (already in requirements.txt)
pip install aiosqlite

# Run full test suite with coverage
pytest tests/ -v --cov=app

# Run specific test file
pytest tests/test_anomaly.py -v
```

---

## Kubernetes Deployment

### Prerequisites
- `kubectl` configured for your cluster
- `kustomize` v5+
- ArgoCD installed in the cluster

### Deploy to Dev

```bash
kubectl apply -k k8s/overlays/dev
```

### Deploy to Prod (via ArgoCD)

```bash
# 1. Install ArgoCD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# 2. Apply the Application manifest
kubectl apply -f gitops/apps/argocd-app.yaml

# 3. ArgoCD will auto-sync the prod overlay from your GitOps repo
# Access ArgoCD UI:
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

### Manual kubectl apply

```bash
# Apply base manifests
kubectl apply -k k8s/base

# Apply monitoring
kubectl apply -f k8s/monitoring/metrics-server.yaml

# Apply scheduled scaling (requires KEDA)
helm repo add kedacore https://kedacore.github.io/charts
helm install keda kedacore/keda --namespace keda --create-namespace
kubectl apply -f k8s/monitoring/scheduled-scaling.yaml
```

---

## Infrastructure (Terraform)

```bash
cd terraform/environments/prod

# Copy and fill in variables
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with real values

# Initialize (creates S3 backend)
terraform init

# Preview changes
terraform plan

# Apply
terraform apply

# Update kubeconfig after cluster creation
aws eks update-kubeconfig --region us-east-1 --name gameops-prod
```

---

## CI/CD Flow

```
Developer pushes to main
        │
        ▼
GitHub Actions CI (.github/workflows/ci.yml)
  ├── Backend: ruff lint → pytest → coverage
  ├── Frontend: eslint → vite build
  └── Docker: build + push to Docker Hub
        │
        ▼ (on success)
GitHub Actions CD (.github/workflows/cd.yml)
  └── Update image tags in GitOps repo → commit + push
        │
        ▼
ArgoCD (gitops/apps/argocd-app.yaml)
  └── Detects change → syncs manifests → rolling deploy
```

---

## Suspicious Player Detection Rules

| Rule | Condition | Risk Level |
|------|-----------|-----------|
| `high_score_per_minute` | SPM ≥ 500 | High |
| `elevated_score_per_minute` | SPM ≥ 300 | Medium |
| `godmode_detected` | 0 deaths + kills ≥ 30 | High |
| `short_match_high_score` | Duration ≤ 120s + score ≥ 800 | High |
| `performance_spike` | SPM ≥ 3× historical average | Medium |
| Escalation | Any rule + ≥ 3 prior flags | Upgraded to High |

> Players are flagged for review only. No automatic banning.

---

## Leaderboard Algorithm

```
Composite Score = (total_score × 0.5)
               + (avg_kd_ratio × 1000 × 0.3)
               + (max(0, 500 - total_deaths) × 0.1)
               + (consistency × 500 × 0.1)

Tie-breaking: composite_score → avg_kd_ratio → total_deaths (asc) → consistency
Minimum matches: 5 (configurable)
High-risk players: excluded from leaderboard
Redis TTL: 5 minutes (auto-refreshes on score submission)
```

---

## Scaling Configuration

| Event | Min Replicas | Max Replicas |
|-------|-------------|-------------|
| Weekdays (default) | 2 | 8 |
| Weekday evening 5pm-midnight | 8 | 20 |
| Weekend tournaments 10am-10pm | 15 | 20 |
| Off-peak 2am-6am | 1 | 4 |

HPA triggers: CPU > 70%, Memory > 75%

---

## Monitoring Stack

- **Metrics**: Kubernetes Metrics Server → HPA
- **Logs**: Loki + Promtail (centralized log aggregation)
- **Alerts**: Alertmanager → Slack webhook + Email
- **App health**: `/health` (liveness), `/ready` (readiness), `/metrics`

Alert rules:
- Pod crash-looping (> 3 restarts in 15 min) → Critical
- Pod not ready for > 5 min → Critical
- CPU > 85% for 10 min → Warning
- Memory > 85% for 10 min → Warning
- Backend unreachable for 2 min → Critical
- HTTP error rate > 5% for 5 min → Warning

---

## Required GitHub Secrets

| Secret | Description |
|--------|-------------|
| `DOCKERHUB_USERNAME` | Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token |
| `GITOPS_TOKEN` | GitHub PAT for GitOps repo write access |
| `SLACK_WEBHOOK_URL` | Slack incoming webhook URL |
| `AWS_ACCESS_KEY_ID` | AWS credentials for Terraform |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials for Terraform |
| `TF_DB_USERNAME` | RDS database username |
| `TF_DB_PASSWORD` | RDS database password |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy (async), Alembic, Pydantic v2 |
| Cache | Redis 7 (Sorted Sets for leaderboard ranking) |
| Database | PostgreSQL 16 |
| Frontend | React 18, Vite, Bootstrap 5, Axios |
| Container | Docker, multi-stage builds |
| Orchestration | Kubernetes (EKS), Kustomize |
| Autoscaling | HPA (CPU/memory) + KEDA (cron-based) |
| GitOps | ArgoCD |
| CI/CD | GitHub Actions |
| IaC | Terraform (VPC, EKS, RDS, ElastiCache) |
| Logging | Loki + Promtail |
| Alerting | Alertmanager → Slack + Email |
