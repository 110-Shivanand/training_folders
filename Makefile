##############################################################################
# Game Ops System — Developer Makefile
##############################################################################

.PHONY: help up down build logs test lint fmt clean k8s-dev k8s-prod tf-plan tf-apply

help:
	@echo ""
	@echo "  Game Ops System — available targets"
	@echo ""
	@echo "  Local development:"
	@echo "    make up          Start all services with Docker Compose"
	@echo "    make down        Stop and remove containers"
	@echo "    make build       Rebuild Docker images"
	@echo "    make logs        Tail all container logs"
	@echo ""
	@echo "  Backend:"
	@echo "    make test        Run pytest with coverage"
	@echo "    make lint        Run ruff linter"
	@echo "    make fmt         Run ruff formatter"
	@echo ""
	@echo "  Kubernetes:"
	@echo "    make k8s-dev     Apply k8s dev overlay"
	@echo "    make k8s-prod    Apply k8s prod overlay (via ArgoCD)"
	@echo ""
	@echo "  Terraform:"
	@echo "    make tf-plan ENV=dev    Plan infrastructure changes"
	@echo "    make tf-apply ENV=dev   Apply infrastructure changes"
	@echo ""

# ── Docker Compose ─────────────────────────────────────────────────────────
up:
	docker compose up --build -d
	@echo "  Frontend : http://localhost:3000"
	@echo "  Backend  : http://localhost:8000"
	@echo "  Swagger  : http://localhost:8000/docs"

down:
	docker compose down -v

build:
	docker compose build --no-cache

logs:
	docker compose logs -f

# ── Backend ────────────────────────────────────────────────────────────────
test:
	cd backend && pip install aiosqlite -q && pytest tests/ -v --cov=app --cov-report=term-missing

lint:
	cd backend && pip install ruff -q && ruff check app/ tests/

fmt:
	cd backend && ruff format app/ tests/

# ── Kubernetes ─────────────────────────────────────────────────────────────
k8s-dev:
	kubectl apply -k k8s/overlays/dev

k8s-prod:
	kubectl apply -k k8s/overlays/prod

# ── Terraform ──────────────────────────────────────────────────────────────
ENV ?= dev

tf-plan:
	cd terraform/environments/$(ENV) && terraform init && terraform plan

tf-apply:
	cd terraform/environments/$(ENV) && terraform init && terraform apply -auto-approve

tf-destroy:
	@echo "WARNING: This will DESTROY infrastructure in $(ENV)!"
	@read -p "Type 'yes' to confirm: " CONFIRM && [ "$$CONFIRM" = "yes" ] || exit 1
	cd terraform/environments/$(ENV) && terraform destroy

# ── Simulate data ──────────────────────────────────────────────────────────
simulate:
	curl -s -X POST http://localhost:8000/api/v1/simulate-match \
	  -H "Content-Type: application/json" \
	  -d '{"num_players": 50, "num_matches_per_player": 10, "regions": ["NA","EU","ASIA"]}' \
	  | python -m json.tool
