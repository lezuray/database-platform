# `database-platform`

> End-to-end DevOps & database inventory platform — FastAPI, PostgreSQL, Docker, Terraform, Kubernetes (Kind + Helm), Prometheus & Grafana, GitHub Actions, ArgoCD GitOps, and Locust autoscaling.

[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)](.github/workflows/ci-cd.yaml)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Kind%20%2B%20Helm-326CE5?style=flat-square&logo=kubernetes&logoColor=white)](helm/devops-platform/Chart.yaml)
[![GitOps](https://img.shields.io/badge/GitOps-ArgoCD-EF7B4D?style=flat-square&logo=argo&logoColor=white)](argocd/application.yaml)
[![Monitoring](https://img.shields.io/badge/Observability-Prometheus%20%2B%20Grafana-E6522C?style=flat-square&logo=prometheus&logoColor=white)](monitoring/)
[![IaC](https://img.shields.io/badge/IaC-Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white)](terraform/main.tf)

---

## Architecture

```text
                        ┌──────────────────────────────────────────────┐
                        │               GitHub (main)                  │
                        │   flake8 ─▶ pytest (pg16) ─▶ ghcr.io image   │
                        └──────────────────────┬───────────────────────┘
                                               │ GitOps sync
                                               ▼
┌──────────────┐        ┌──────────────────────────────────────────────┐
│  Locust      │        │           Kind Cluster (3 nodes)             │
│  Load Test   ├───────▶│                                              │
│  :8089       │        │  ┌─────────────┐         ┌────────────────┐  │
└──────────────┘        │  │  ArgoCD     │────────▶│ Helm Release   │  │
                        │  │  :30100     │  sync   │ (platform)     │  │
                        │  └─────────────┘         └───────┬────────┘  │
                        │                                  │           │
┌──────────────┐        │  ┌───────────────────────────────▼────────┐  │
│  Browser /   ├───────▶│  │  FastAPI Pods (HPA: 2 ─▶ 10 replicas)  │  │
│  API Client  │ :30080 │  │  /api/v1/servers  /healthz  /metrics   │  │
└──────────────┘        │  └───────────────┬───────────────┬────────┘  │
                        │                  │               │           │
                        │                  ▼               │           │
                        │  ┌──────────────────────┐        │           │
                        │  │ PostgreSQL 16        │        │           │
                        │  │ StatefulSet + 1Gi PVC│        │           │
                        │  └──────────▲───────────┘        │           │
                        │             │                    │           │
                        │  ┌──────────┴───────────┐        │           │
                        │  │ postgres-exporter    │        │           │
                        │  │ :9187                │        │           │
                        │  └──────────┬───────────┘        │           │
                        │             │    ServiceMonitors  │           │
                        │             ▼                    ▼           │
                        │  ┌────────────────────────────────────────┐  │
                        │  │ kube-prometheus-stack                  │  │
                        │  │ Prometheus ──▶ Grafana (:30090)        │  │
                        │  └────────────────────────────────────────┘  │
                        └──────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **API** | `FastAPI` + `SQLAlchemy` + `Pydantic` | Database server inventory REST API (`Python 3.11`) |
| **Database** | `PostgreSQL 16` (`StatefulSet` + `PVC`) | Persistent storage with tuned pool (`5 + 5` per pod) |
| **Containers** | `Docker` (multi-stage) + `Docker Compose` | Non-root slim image & local dev stack |
| **IaC** | `Terraform` (`kreuzwerker/docker`) | Declarative provisioning of local DB network, volume, container |
| **Orchestration** | `Kind` + `Helm` + `metrics-server` + `HPA` | 3-node K8s cluster with CPU-based autoscaling (`2..10` pods) |
| **Observability** | `Prometheus` + `Grafana` + `postgres-exporter` | App metrics (`/metrics`), DB metrics (`:9187`), exported dashboards |
| **CI/CD** | `GitHub Actions` | Automated `flake8` lint, `pytest` against Postgres 16, `ghcr.io` push |
| **GitOps** | `ArgoCD` | Automated sync (`prune` + `selfHeal`, HPA replica diff ignored) |
| **Load Testing** | `Locust` | Traffic simulation for HPA & Grafana verification |

---

## Quick Start

> [!NOTE]
> On Windows, run `make` targets from **Git Bash** or **WSL** (or run the underlying `kind`/`helm`/`kubectl` commands directly in PowerShell — see [`runbook.md`](runbook.md)).

```bash
# 1. Create the 3-node Kind cluster
make setup

# 2. Build the container image and load it into Kind
make build

# 3. Deploy the app + PostgreSQL StatefulSet via Helm
make deploy

# 4. Install Prometheus, Grafana, and PostgreSQL Exporter
make monitor

# 5. Install ArgoCD for GitOps
make gitops

# 6. Check cluster status
make status
```

### Local Endpoints

| Service | URL | Notes |
|---|---|---|
| **API & Swagger UI** | `http://localhost:30080/docs` | `NodePort 30080` |
| **Prometheus Metrics** | `http://localhost:30080/metrics` | FastAPI + custom DB pool/inventory gauges |
| **Grafana** | `http://localhost:30090` | Default: `admin` / `admin123` |
| **ArgoCD** | `https://localhost:30100` | Self-signed TLS; password from `argocd-initial-admin-secret` |
| **Locust UI** | `http://localhost:8089` | `python -m locust -f loadtest/locustfile.py --host=http://localhost:30080` |

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/healthz` | Liveness probe (`SELECT version()`) + updates pool gauges |
| `GET` | `/readyz` | Readiness probe (`SELECT 1 FROM servers LIMIT 1`) |
| `GET` | `/metrics` | Prometheus scrape endpoint |
| `POST` | `/api/v1/servers` | Register a database server (`postgresql`, `oracle`, `mysql`, `aurora-*`) |
| `GET` | `/api/v1/servers` | List servers (filterable by `environment`, `engine`, `status`, paginated) |
| `GET` | `/api/v1/servers/{server_id}` | Fetch a single server record |
| `PUT` | `/api/v1/servers/{server_id}` | Partial update of server fields |
| `PATCH` | `/api/v1/servers/{server_id}/decommission` | Soft-delete (`status = decommissioned`) |
| `DELETE` | `/api/v1/servers/{server_id}` | Hard-delete a server record |
| `GET` | `/api/v1/stats` | Inventory breakdown by environment, engine, and status |

---

## Repository Layout

```text
database-platform/
├── .github/workflows/ci-cd.yaml   # Lint (flake8) -> Test (pytest + pg16) -> Build/Push (ghcr.io)
├── app/
│   ├── main.py                    # FastAPI routes, lifespan DDL, Prometheus instrumentation
│   ├── database.py                # SQLAlchemy engine & connection pool
│   ├── models.py                  # Server ORM model
│   ├── schemas.py                 # Pydantic request/response validation
│   └── metrics.py                 # Custom DB pool & inventory Prometheus gauges/histograms
├── argocd/application.yaml        # ArgoCD GitOps Application manifest
├── helm/devops-platform/          # Helm chart (Deployment, Service, StatefulSet, HPA, ConfigMap, Secret)
├── kubernetes/
│   ├── postgres-exporter.yaml     # Prometheus PostgreSQL exporter Deployment & Service
│   └── service-monitors.yaml      # ServiceMonitors for FastAPI & postgres-exporter
├── loadtest/locustfile.py         # Locust user behavior & traffic weights
├── monitoring/                    # Exported Grafana dashboard JSONs (PostgreSQL & Node Exporter)
├── terraform/                     # Terraform HCL for local PostgreSQL container/network/volume
├── tests/test_health.py           # Schema & health structure tests
├── Dockerfile                     # Multi-stage non-root Python 3.11 build
├── docker-compose.yml             # Local app + Postgres 16 compose stack
├── kind-cluster.yaml              # 3-node Kind cluster with NodePort mappings
├── Makefile                       # Workflow shortcuts
└── runbook.md                     # Step-by-step build & troubleshooting runbook
```

---

## Cleanup

```bash
make clean
```
