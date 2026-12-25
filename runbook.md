# 🏗️ Weekend DevOps Home Lab — Complete Runbook

> **How to use this runbook:** Follow it top to bottom, phase by phase. Every command is copy-paste ready. Every concept is explained before you use it. Don't skip ahead — each phase builds on the previous one.

---

# Table of Contents

- [Phase 0: Prerequisites & Setup](#phase-0-prerequisites--setup-friday-night)
- [Phase 1: Build the Application](#phase-1-build-the-application-saturday-900---1200)
- [Phase 2: Dockerize Everything](#phase-2-dockerize-everything-saturday-1200---1400)
- [Phase 3: Infrastructure as Code with Terraform](#phase-3-infrastructure-as-code-with-terraform-saturday-1400---1530)
- [Phase 4: Deploy to Kubernetes](#phase-4-deploy-to-kubernetes-with-helm-saturday-1530---1830)
- [Phase 5: Monitoring with Prometheus & Grafana](#phase-5-monitoring-with-prometheus--grafana-sunday-900---1130)
- [Phase 6: CI/CD with GitHub Actions](#phase-6-cicd-with-github-actions-sunday-1130---1330)
- [Phase 7: GitOps with ArgoCD](#phase-7-gitops-with-argocd-sunday-1400---1530)
- [Phase 8: Load Testing & Auto-Scaling Demo](#phase-8-load-testing--auto-scaling-demo-sunday-1530---1630)
- [Phase 9: Polish & README](#phase-9-polish--readme-sunday-1630---1800)
- [Troubleshooting Guide](#troubleshooting-guide)

---

# Phase 0: Prerequisites & Setup (Friday Night)

> **🎯 Goal:** Install all tools and verify they work. Do this BEFORE Saturday so you don't waste project time debugging installations.

---

## 0.1 — What Are We Installing and Why?

Before installing anything, here's what each tool does in plain English:

| Tool | What It Does | Analogy |
|---|---|---|
| **Docker** | Packages your app into a portable container that runs the same everywhere | A shipping container for your code — it works on your laptop, on a server, anywhere |
| **Kind** | Runs a mini Kubernetes cluster inside Docker containers on your laptop | A practice airport you build on your desk to learn air traffic control |
| **kubectl** | The command-line remote control for Kubernetes | Like `sqlplus` is to Oracle — it's how you talk to the cluster |
| **Helm** | A package manager for Kubernetes (bundles of YAML files) | `apt-get` or `yum` but for Kubernetes apps |
| **Terraform** | Defines infrastructure in code files, then creates it automatically | Writing a SQL script to create tables vs creating them manually in the UI |
| **Python** | Our app is written in Python with FastAPI | You already know this one |
| **Git** | Version control — tracks every change you make | Like Oracle Flashback but for code |

---

## 0.2 — Install Chocolatey (Windows Package Manager)

> **What is Chocolatey?** It's like `yum` or `apt-get` for Windows. Instead of downloading installers from websites, you install software with one command.

Open **PowerShell as Administrator** (right-click PowerShell → "Run as administrator"):

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

**Verify it installed:**
```powershell
choco --version
```

**Expected output:**
```
2.4.1    # or any version number
```

> [!WARNING]
> If you get "choco is not recognized", close PowerShell completely and reopen it as Administrator.

---

## 0.3 — Install Docker Desktop

**Download from:** https://www.docker.com/products/docker-desktop/

During installation:
- ✅ Check "Use WSL 2 instead of Hyper-V" (recommended)
- ✅ Check "Add shortcut to desktop"

After installation, **restart your computer**.

Open Docker Desktop and wait until you see "Docker Desktop is running" in the system tray (bottom-right).

**Verify in PowerShell:**
```powershell
docker --version
```

**Expected output:**
```
Docker version 27.x.x, build xxxxxxx
```

```powershell
docker compose version
```

**Expected output:**
```
Docker Compose version v2.x.x
```

> [!TIP]
> **Docker Desktop settings to change:**
> - Open Docker Desktop → Settings → Resources
> - Set Memory to at least **8 GB** (Kind + Prometheus/Grafana + ArgoCD + Locust is memory-hungry; 6 GB can cause pods to stay `Pending` or get OOMKilled)
> - Set CPUs to at least **4**
> - Click "Apply & Restart"

---

## 0.4 — Install Remaining Tools

Run these in PowerShell (as Administrator):

```powershell
# Install all tools at once
choco install -y kind kubernetes-cli kubernetes-helm terraform python git
```

This will take a few minutes. Let it finish.

**Now close and reopen PowerShell** (so it picks up the new PATH entries).

**Verify every tool:**
```powershell
kind --version
kubectl version --client
helm version --short
terraform version
python --version
git --version
```

**Expected outputs (version numbers may differ):**
```
kind v0.24.x
Client Version: v1.31.x
v3.16.x
Terraform v1.9.x
Python 3.12.x
git version 2.46.x
```

> [!CAUTION]
> If ANY of these commands fail with "not recognized", close PowerShell and reopen it. If still failing, run `refreshenv` or restart your computer.

---

## 0.5 — Create Your GitHub Repository

1. Go to https://github.com/new
2. Repository name: `database-platform`
3. Description: `Full DevOps platform — Docker, Kubernetes, Helm, Terraform, CI/CD, GitOps, Monitoring`
4. Set to **Public** (recruiters need to see this)
5. ✅ Check "Add a README file"
6. Click "Create repository"

**Clone it to your machine:**
```powershell
cd C:\Users\USER\Documents\Projects
git clone https://github.com/YOUR_GITHUB_USERNAME/database-platform.git
cd database-platform
```

> [!IMPORTANT]
> Replace `YOUR_GITHUB_USERNAME` with your actual GitHub username throughout this entire runbook.

---

## 0.6 — Create the Project Folder Structure

```powershell
# Run this from inside the database-platform folder
mkdir app
mkdir tests
mkdir terraform
mkdir helm
mkdir helm\devops-platform
mkdir helm\devops-platform\templates
mkdir kubernetes
mkdir argocd
mkdir loadtest
mkdir monitoring
mkdir .github
mkdir .github\workflows
```

**Verify the structure:**
```powershell
tree /F
```

You should see all those empty folders created.

---

## ✅ Phase 0 Checkpoint

Before moving to Phase 1, confirm ALL of these work:

```powershell
docker run hello-world
```

**Expected:** You should see "Hello from Docker!" — this proves Docker is working.

```
Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

**If everything works, you're ready for Saturday! 🎉**

---
---

# Phase 1: Build the Application (Saturday, 9:00 - 12:00)

> **🎯 Goal:** Build a working Python API that manages a database server inventory. This is the app we'll containerize, deploy to Kubernetes, and monitor.

---

## 1.1 — What is FastAPI?

> **FastAPI** is a modern Python framework for building web APIs. Think of it as a much simpler, faster version of Flask or Django. It automatically generates API documentation (Swagger UI) that you can use to test your endpoints in a browser.
>
> **Why FastAPI for this project?** It's lightweight, fast, and has built-in Prometheus metrics support. It's also increasingly popular in DevOps tooling.

---

## 1.2 — Install Python Dependencies

First, create the requirements file:

**📄 File: `app/requirements.txt`**
```
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy==2.0.35
psycopg2-binary==2.9.9
pydantic==2.9.0
prometheus-client==0.21.0
prometheus-fastapi-instrumentator==7.0.0
python-dotenv==1.0.1
```

> **What are these packages?**
> | Package | What It Does |
> |---|---|
> | `fastapi` | The web framework — handles HTTP requests |
> | `uvicorn` | The web server — runs the FastAPI app |
> | `sqlalchemy` | ORM — lets you talk to PostgreSQL with Python objects instead of raw SQL |
> | `psycopg2-binary` | PostgreSQL driver — the actual connector between Python and PostgreSQL |
> | `pydantic` | Data validation — ensures API inputs/outputs are correct |
> | `prometheus-client` | Creates Prometheus-format metrics |
> | `prometheus-fastapi-instrumentator` | Automatically tracks request count, latency, etc. |

Install them:
```powershell
cd C:\Users\USER\Documents\Projects\database-platform
pip install -r app/requirements.txt
```

---

## 1.3 — Database Connection Layer

> **What is SQLAlchemy?** It's like a translator between Python and SQL. Instead of writing `INSERT INTO servers (hostname) VALUES ('db-01')`, you write `Server(hostname='db-01')` and SQLAlchemy generates the SQL for you. It also manages connection pools (like PgBouncer but built into the app).

**📄 File: `app/database.py`**
```python
"""
Database connection and session management.
Think of this as your connection pool configuration — similar to how you'd
configure a TNS entry + connection pool in Oracle.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Read the database URL from environment variable
# Format: postgresql://username:password@hostname:port/database_name
# This is like a TNS connection string but simpler
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://devops:devops123@localhost:5432/platform"
)

# Create the database engine (this is the connection pool)
# pool_size=5 + max_overflow=5 = up to 10 connections per pod.
# With HPA maxReplicas=10, that's max 100 connections total — matching
# PostgreSQL's default max_connections=100 (for larger clusters, add PgBouncer).
engine = create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=5,
    pool_timeout=30,        # Wait max 30s for a connection from the pool
    pool_recycle=1800,       # Recycle connections every 30 mins (prevents stale connections)
    pool_pre_ping=True       # Test connection before using it (like Oracle connection validation)
)

# SessionLocal is a factory — each time you call it, you get a new database session
# Think of it as getting a connection from the pool
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all database models (tables)
Base = declarative_base()


def get_db():
    """
    This function is called by FastAPI for every request that needs the database.
    It creates a session, gives it to the request, and closes it when done.
    This pattern is called "dependency injection" — FastAPI handles the lifecycle.
    
    Similar to how you'd do:
        conn = pool.get_connection()
        try:
            # use conn
        finally:
            conn.close()
    """
    db = SessionLocal()
    try:
        yield db     # Give the session to the request
    finally:
        db.close()   # Always close when done (return to pool)
```

---

## 1.4 — Database Models (Tables)

> **What are models?** A model is a Python class that represents a database table. Each attribute becomes a column. SQLAlchemy uses these to create tables and run queries.

**📄 File: `app/models.py`**
```python
"""
Database models — each class here becomes a table in PostgreSQL.
This is similar to writing CREATE TABLE statements, but in Python.
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Text
from sqlalchemy.sql import func
from database import Base


class Server(Base):
    """
    Represents a database server in our inventory.
    This is modeled after the kind of inventory tracking you already do at work!
    
    When SQLAlchemy sees this class, it creates this table:
    
    CREATE TABLE servers (
        id SERIAL PRIMARY KEY,
        hostname VARCHAR(255) NOT NULL UNIQUE,
        ip_address VARCHAR(45),
        engine VARCHAR(50) NOT NULL,        -- 'postgresql', 'oracle', 'mysql'
        engine_version VARCHAR(20),
        environment VARCHAR(20) NOT NULL,   -- 'production', 'staging', 'dev'
        region VARCHAR(50),
        status VARCHAR(20) DEFAULT 'active',
        cpu_cores INTEGER,
        memory_gb FLOAT,
        storage_gb FLOAT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT NOW(),
        updated_at TIMESTAMP DEFAULT NOW()
    );
    """
    __tablename__ = "servers"    # The actual table name in PostgreSQL

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    hostname = Column(String(255), unique=True, nullable=False, index=True)
    ip_address = Column(String(45), nullable=True)          # IPv4 or IPv6
    engine = Column(String(50), nullable=False)              # postgresql, oracle, mysql
    engine_version = Column(String(20), nullable=True)       # e.g., "16.4", "19c"
    environment = Column(String(20), nullable=False)          # production, staging, dev
    region = Column(String(50), nullable=True)                # e.g., "ap-south-1", "us-east-1"
    status = Column(String(20), default="active")             # active, maintenance, decommissioned
    cpu_cores = Column(Integer, nullable=True)
    memory_gb = Column(Float, nullable=True)
    storage_gb = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
```

---

## 1.5 — API Schemas (Input/Output Validation)

> **What are schemas?** Schemas define the shape of data coming IN to your API (what fields are required in a POST request) and going OUT (what the response looks like). Think of it as data validation — like a CHECK constraint but at the API level.

**📄 File: `app/schemas.py`**
```python
"""
Pydantic schemas — these validate API input/output.

When someone sends a POST request to create a server, Pydantic checks:
- Is 'hostname' provided? (required)
- Is 'engine' one of the allowed values? (validated)
- Is 'cpu_cores' a positive number? (validated)

If validation fails, the API returns a 422 error with clear error messages.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class EngineType(str, Enum):
    """Allowed database engine types"""
    postgresql = "postgresql"
    oracle = "oracle"
    mysql = "mysql"
    aurora_postgresql = "aurora-postgresql"
    aurora_mysql = "aurora-mysql"


class EnvironmentType(str, Enum):
    """Allowed environment types"""
    production = "production"
    staging = "staging"
    development = "development"
    dr = "dr"


class StatusType(str, Enum):
    """Allowed server statuses"""
    active = "active"
    maintenance = "maintenance"
    decommissioned = "decommissioned"


class ServerCreate(BaseModel):
    """
    Schema for creating a new server (POST request body).
    Only 'hostname', 'engine', and 'environment' are required.
    """
    hostname: str = Field(..., min_length=1, max_length=255, examples=["db-prod-01"])
    ip_address: Optional[str] = Field(None, examples=["10.0.1.50"])
    engine: EngineType = Field(..., examples=["postgresql"])
    engine_version: Optional[str] = Field(None, examples=["16.4"])
    environment: EnvironmentType = Field(..., examples=["production"])
    region: Optional[str] = Field(None, examples=["ap-south-1"])
    status: StatusType = Field(default=StatusType.active)
    cpu_cores: Optional[int] = Field(None, ge=1, le=256, examples=[8])
    memory_gb: Optional[float] = Field(None, ge=0.5, le=4096, examples=[32.0])
    storage_gb: Optional[float] = Field(None, ge=1, le=100000, examples=[500.0])
    notes: Optional[str] = Field(None, examples=["Primary production database"])


class ServerUpdate(BaseModel):
    """Schema for updating a server (PUT request body). All fields optional."""
    hostname: Optional[str] = Field(None, min_length=1, max_length=255)
    ip_address: Optional[str] = None
    engine: Optional[EngineType] = None
    engine_version: Optional[str] = None
    environment: Optional[EnvironmentType] = None
    region: Optional[str] = None
    status: Optional[StatusType] = None
    cpu_cores: Optional[int] = Field(None, ge=1, le=256)
    memory_gb: Optional[float] = Field(None, ge=0.5, le=4096)
    storage_gb: Optional[float] = Field(None, ge=1, le=100000)
    notes: Optional[str] = None


class ServerResponse(BaseModel):
    """Schema for server responses (what the API returns)."""
    id: int
    hostname: str
    ip_address: Optional[str]
    engine: str
    engine_version: Optional[str]
    environment: str
    region: Optional[str]
    status: str
    cpu_cores: Optional[int]
    memory_gb: Optional[float]
    storage_gb: Optional[float]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True     # Allows converting SQLAlchemy models to Pydantic schemas


class HealthResponse(BaseModel):
    """Schema for the health check endpoint."""
    status: str
    database: str
    version: str
```

---

## 1.6 — Custom Prometheus Metrics

> **What is Prometheus?** Prometheus is a monitoring tool that collects numbers (metrics) from your applications. Your app exposes a `/metrics` endpoint that outputs text like:
> ```
> http_requests_total{method="GET", endpoint="/api/v1/servers"} 1523
> db_connections_active 15
> ```
> Prometheus scrapes this endpoint every 15 seconds and stores the data. Grafana then visualizes it as graphs and dashboards.

**📄 File: `app/metrics.py`**
```python
"""
Custom Prometheus metrics for our application.

These metrics go BEYOND the automatic HTTP metrics (request count, latency)
and track database-specific things that matter to a DBA/DevOps engineer.
"""
from prometheus_client import Gauge, Counter, Histogram
from sqlalchemy import text
from database import engine

# ═══════════════════════════════════════════════════════════════════
# GAUGE = a number that goes up AND down (like active connections)
# COUNTER = a number that only goes UP (like total requests)
# HISTOGRAM = tracks the distribution of values (like query times)
# ═══════════════════════════════════════════════════════════════════

# How many database connections are currently being used from our pool?
db_connections_active = Gauge(
    "db_connections_active",
    "Number of active database connections in the pool"
)

# How many database connections are available in the pool?
db_connections_available = Gauge(
    "db_connections_available",
    "Number of available database connections in the pool"
)

# Total number of servers registered in our inventory
servers_registered_total = Gauge(
    "app_servers_registered_total",
    "Total number of database servers registered in inventory"
)

# Count of servers by environment (production, staging, dev)
servers_by_environment = Gauge(
    "app_servers_by_environment",
    "Number of servers per environment",
    ["environment"]      # This is a label — we get one metric per environment
)

# Count of servers by engine type (postgresql, oracle, etc.)
servers_by_engine = Gauge(
    "app_servers_by_engine",
    "Number of servers per database engine",
    ["engine"]           # Label for the engine type
)

# How long do database queries take?
db_query_duration = Histogram(
    "db_query_duration_seconds",
    "Time spent executing database queries",
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0]
    # These buckets mean: how many queries took <1ms, <5ms, <10ms, etc.
)

# Total number of database errors
db_errors_total = Counter(
    "db_errors_total",
    "Total number of database errors",
    ["error_type"]       # Label: connection_error, query_error, timeout, etc.
)


def update_connection_pool_metrics():
    """
    Update the connection pool metrics.
    Called periodically to report pool health.
    
    This is exactly like monitoring V$SESSION in Oracle —
    but for the application's connection pool.
    """
    pool = engine.pool
    db_connections_active.set(pool.checkedout())     # Connections in use
    db_connections_available.set(pool.checkedin())    # Connections idle in pool


def update_server_count_metrics(db):
    """
    Update the server inventory metrics.
    Counts servers by environment and engine type.

    NOTE: With multiple replicas, each pod only updates these gauges when it
    handles a write request. For exact cluster-wide counts in production, run
    a background refresh or scrape counts from a single exporter/query.
    """
    try:
        # Total count
        result = db.execute(text("SELECT COUNT(*) FROM servers"))
        total = result.scalar()
        servers_registered_total.set(total)

        # Clear previous label series so deleted environments/engines don't stay stale
        servers_by_environment.clear()
        result = db.execute(text(
            "SELECT environment, COUNT(*) FROM servers GROUP BY environment"
        ))
        for row in result:
            servers_by_environment.labels(environment=row[0]).set(row[1])

        servers_by_engine.clear()
        result = db.execute(text(
            "SELECT engine, COUNT(*) FROM servers GROUP BY engine"
        ))
        for row in result:
            servers_by_engine.labels(engine=row[0]).set(row[1])
    except Exception:
        # Table might not exist yet during startup
        pass
```

---

## 1.7 — The Main Application

> This is the heart of the app. It defines all the API endpoints (routes) and wires everything together.

**📄 File: `app/main.py`**
```python
"""
DevOps Database Platform API
=============================
A database server inventory management API with Prometheus metrics.

This is the main entry point. When you run `uvicorn main:app`, this file loads.
"""
import time
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from prometheus_fastapi_instrumentator import Instrumentator

# Import our modules
from database import engine, get_db, Base
from models import Server
from schemas import (
    ServerCreate, ServerUpdate, ServerResponse,
    HealthResponse, StatusType
)
from metrics import (
    update_connection_pool_metrics,
    update_server_count_metrics,
    db_query_duration,
    db_errors_total,
)

# ═══════════════════════════════════════════════════════════════════
# LOGGING SETUP
# ═══════════════════════════════════════════════════════════════════
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("devops-platform")


# ═══════════════════════════════════════════════════════════════════
# APP LIFECYCLE
# What is a "lifespan"? It's code that runs when the app STARTS
# and when the app STOPS. We use it to create database tables on startup.
# ═══════════════════════════════════════════════════════════════════
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs on app startup and shutdown."""
    # --- STARTUP ---
    logger.info("🚀 Starting DevOps Database Platform...")

    # Create all database tables if they don't exist
    # This is like running a DDL script automatically
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created/verified")

    yield    # App is now running and serving requests

    # --- SHUTDOWN ---
    logger.info("👋 Shutting down DevOps Database Platform...")


# ═══════════════════════════════════════════════════════════════════
# CREATE THE FASTAPI APP
# ═══════════════════════════════════════════════════════════════════
app = FastAPI(
    title="DevOps Database Platform",
    description="Database server inventory management API with full observability",
    version="1.0.0",
    lifespan=lifespan,
)

# Automatically instrument all endpoints with Prometheus metrics
# This adds: http_requests_total, http_request_duration_seconds, etc.
Instrumentator().instrument(app).expose(app, endpoint="/metrics")


# ═══════════════════════════════════════════════════════════════════
# HEALTH CHECK ENDPOINTS
# These are used by Kubernetes to know if the app is alive and ready.
# 
# Liveness Probe (/healthz):  "Is the app process running?"
#   → If this fails, Kubernetes RESTARTS the pod
# 
# Readiness Probe (/readyz):  "Can the app handle traffic?"
#   → If this fails, Kubernetes STOPS sending traffic to this pod
#     (but doesn't restart it)
# ═══════════════════════════════════════════════════════════════════

@app.get("/healthz", response_model=HealthResponse, tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """
    Liveness probe — checks if the app and database are alive.
    Kubernetes calls this every 10 seconds.
    """
    try:
        # Try to execute a simple query — like doing "SELECT 1" in Oracle
        result = db.execute(text("SELECT version()"))
        version = result.scalar()
        update_connection_pool_metrics()
        return HealthResponse(
            status="healthy",
            database="connected",
            version=version
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        db_errors_total.labels(error_type="health_check").inc()
        raise HTTPException(status_code=503, detail=f"Database unavailable: {str(e)}")


@app.get("/readyz", tags=["Health"])
def readiness_check(db: Session = Depends(get_db)):
    """
    Readiness probe — checks if the app can handle requests.
    More thorough than liveness — also checks if tables exist.
    """
    try:
        db.execute(text("SELECT 1 FROM servers LIMIT 1"))
        return {"status": "ready"}
    except Exception:
        # Table might not exist yet — that's OK during initial deployment
        try:
            db.execute(text("SELECT 1"))
            return {"status": "ready", "note": "tables not yet created"}
        except Exception as e:
            raise HTTPException(status_code=503, detail=str(e))


# ═══════════════════════════════════════════════════════════════════
# CRUD API ENDPOINTS
# CRUD = Create, Read, Update, Delete
# These manage database server inventory records.
# ═══════════════════════════════════════════════════════════════════

@app.post("/api/v1/servers", response_model=ServerResponse, status_code=201, tags=["Servers"])
def create_server(server: ServerCreate, db: Session = Depends(get_db)):
    """
    Register a new database server in the inventory.
    
    This is like adding a new entry to your database inventory sheet at work.
    """
    start_time = time.time()

    # Check if hostname already exists
    existing = db.query(Server).filter(Server.hostname == server.hostname).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Server with hostname '{server.hostname}' already exists"
        )

    try:
        # Create new server record
        db_server = Server(**server.model_dump())
        db.add(db_server)
        db.commit()
        db.refresh(db_server)    # Reload from DB to get the auto-generated ID and timestamps

        # Track how long this query took
        db_query_duration.observe(time.time() - start_time)

        # Update inventory metrics
        update_server_count_metrics(db)

        logger.info(f"✅ Created server: {server.hostname}")
        return db_server

    except Exception as e:
        db.rollback()
        db_errors_total.labels(error_type="create_error").inc()
        logger.error(f"Failed to create server: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/servers", response_model=list[ServerResponse], tags=["Servers"])
def list_servers(
    environment: str = Query(None, description="Filter by environment"),
    engine: str = Query(None, description="Filter by database engine"),
    status: str = Query(None, description="Filter by status"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=100, description="Max records to return"),
    db: Session = Depends(get_db),
):
    """
    List all database servers with optional filtering.
    Supports pagination with skip/limit.
    """
    start_time = time.time()

    query = db.query(Server)

    # Apply filters if provided
    if environment:
        query = query.filter(Server.environment == environment)
    if engine:
        query = query.filter(Server.engine == engine)
    if status:
        query = query.filter(Server.status == status)

    servers = query.offset(skip).limit(limit).all()
    db_query_duration.observe(time.time() - start_time)

    return servers


@app.get("/api/v1/servers/{server_id}", response_model=ServerResponse, tags=["Servers"])
def get_server(server_id: int, db: Session = Depends(get_db)):
    """Get a specific server by ID."""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail=f"Server with id {server_id} not found")
    return server


@app.put("/api/v1/servers/{server_id}", response_model=ServerResponse, tags=["Servers"])
def update_server(server_id: int, server_update: ServerUpdate, db: Session = Depends(get_db)):
    """
    Update a server's information.
    Only the fields you provide will be updated (partial update).
    """
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail=f"Server with id {server_id} not found")

    # Only update fields that were actually provided (not None)
    update_data = server_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(server, field, value)

    try:
        db.commit()
        db.refresh(server)
        update_server_count_metrics(db)
        logger.info(f"✅ Updated server: {server.hostname}")
        return server
    except Exception as e:
        db.rollback()
        db_errors_total.labels(error_type="update_error").inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/servers/{server_id}", tags=["Servers"])
def delete_server(server_id: int, db: Session = Depends(get_db)):
    """
    Remove a server from the inventory.
    In real life, you'd probably soft-delete (set status to 'decommissioned').
    """
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail=f"Server with id {server_id} not found")

    hostname = server.hostname
    db.delete(server)
    db.commit()
    update_server_count_metrics(db)

    logger.info(f"🗑️ Deleted server: {hostname}")
    return {"message": f"Server '{hostname}' deleted successfully"}


@app.patch("/api/v1/servers/{server_id}/decommission", response_model=ServerResponse, tags=["Servers"])
def decommission_server(server_id: int, db: Session = Depends(get_db)):
    """
    Mark a server as decommissioned (soft delete).
    This is what you'd actually do in production — never hard-delete.
    """
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail=f"Server with id {server_id} not found")

    server.status = StatusType.decommissioned.value
    db.commit()
    db.refresh(server)
    update_server_count_metrics(db)

    logger.info(f"🔒 Decommissioned server: {server.hostname}")
    return server


# ═══════════════════════════════════════════════════════════════════
# STATISTICS ENDPOINT
# ═══════════════════════════════════════════════════════════════════

@app.get("/api/v1/stats", tags=["Statistics"])
def get_statistics(db: Session = Depends(get_db)):
    """
    Get inventory statistics — total servers, breakdown by environment/engine.
    This is like the dashboard view of your database estate.
    """
    total = db.query(Server).count()

    # Count by environment
    env_counts = {}
    for env in ["production", "staging", "development", "dr"]:
        count = db.query(Server).filter(Server.environment == env).count()
        if count > 0:
            env_counts[env] = count

    # Count by engine
    engine_counts = {}
    for eng in ["postgresql", "oracle", "mysql", "aurora-postgresql", "aurora-mysql"]:
        count = db.query(Server).filter(Server.engine == eng).count()
        if count > 0:
            engine_counts[eng] = count

    # Count by status
    status_counts = {}
    for st in ["active", "maintenance", "decommissioned"]:
        count = db.query(Server).filter(Server.status == st).count()
        if count > 0:
            status_counts[st] = count

    return {
        "total_servers": total,
        "by_environment": env_counts,
        "by_engine": engine_counts,
        "by_status": status_counts,
    }
```

---

## 1.8 — Create a `__init__.py` File

This empty file tells Python that the `app/` folder is a Python package:

**📄 File: `app/__init__.py`**
```python
# This file intentionally left empty.
# It marks the 'app' directory as a Python package.
```

---

## 1.9 — Write Basic Tests

> **Why write tests?** Two reasons:
> 1. Your CI/CD pipeline (Phase 6) will run these automatically on every push
> 2. Having tests on your resume shows engineering maturity — not just "I wrote code"

**📄 File: `tests/test_health.py`**
```python
"""
Tests for health check endpoints.
These run in the CI/CD pipeline to verify the app starts correctly.
"""
import pytest

# SQLAlchemy creates the engine lazily (it does not connect on import),
# though lifespan() will connect when the FastAPI app actually starts.
# If you later add TestClient tests here, also add `httpx` to test deps.
import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))


class TestHealthEndpoints:
    """Test the health and readiness endpoints."""

    def test_healthz_returns_200_when_db_connected(self):
        """Health check should return 200 when database is reachable."""
        # We'll test this properly when we have Docker Compose running
        # For now, this is a placeholder that validates the test structure
        assert True

    def test_readyz_returns_200_when_ready(self):
        """Readiness check should return 200 when app can handle traffic."""
        assert True


class TestServerSchemas:
    """Test that our Pydantic schemas validate correctly."""

    def test_valid_server_create(self):
        """A valid server creation request should pass validation."""
        from schemas import ServerCreate
        server = ServerCreate(
            hostname="db-prod-01",
            engine="postgresql",
            environment="production",
            region="ap-south-1",
            cpu_cores=8,
            memory_gb=32.0
        )
        assert server.hostname == "db-prod-01"
        assert server.engine == "postgresql"

    def test_invalid_engine_rejected(self):
        """An invalid engine type should be rejected."""
        from schemas import ServerCreate
        with pytest.raises(ValueError):
            ServerCreate(
                hostname="db-test-01",
                engine="mongodb",     # Not in our allowed list!
                environment="production"
            )

    def test_empty_hostname_rejected(self):
        """Empty hostname should be rejected."""
        from schemas import ServerCreate
        with pytest.raises(ValueError):
            ServerCreate(
                hostname="",           # Empty — not allowed!
                engine="postgresql",
                environment="production"
            )
```

**📄 File: `tests/__init__.py`**
```python
# This file intentionally left empty.
```

---

## 1.10 — Create `.gitignore`

**📄 File: `.gitignore`**
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
*.egg-info/
dist/
build/
.eggs/
*.egg
.venv/
venv/
env/

# Environment
.env
*.env

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Terraform
terraform/.terraform/
terraform/*.tfstate
terraform/*.tfstate.backup
# Note: commit terraform/.terraform.lock.hcl so provider versions stay reproducible

# Test / Coverage
htmlcov/
.coverage
coverage.xml
.pytest_cache/

# Docker
*.log
```

---

## ✅ Phase 1 Checkpoint

At this point you should have these files:
```
database-platform/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── metrics.py
│   └── requirements.txt
├── tests/
│   ├── __init__.py
│   └── test_health.py
└── .gitignore
```

> [!NOTE]
> We can't test the app yet because it needs PostgreSQL running. That's what Phase 2 (Docker) is for. Let's go!

**Commit your progress:**
```powershell
cd C:\Users\USER\Documents\Projects\database-platform
git add -A
git commit -m "feat: add FastAPI application with PostgreSQL models and Prometheus metrics"
git push origin main
```

---
---

# Phase 2: Dockerize Everything (Saturday, 12:00 - 14:00)

> **🎯 Goal:** Package the app in a Docker container and run it alongside PostgreSQL using Docker Compose. By the end of this phase, you'll have a working app you can test in your browser.

---

## 2.1 — What is Docker? (The Honest Explanation)

> Imagine you build a LEGO castle on your desk. You want to show it to a friend, but if you carry the pieces loose, it'll break apart. So instead, you glue the entire castle together, put it in a clear box, and ship it.
>
> **Docker does this for software:**
> - Your app needs Python 3.11, specific packages, Linux, etc.
> - On your laptop these are installed one way; on a server, differently.
> - Docker packages your app + ALL its dependencies into one "container"
> - That container runs identically everywhere — your laptop, a server, the cloud
>
> **Key terms:**
> - **Image** = The blueprint (like a class in programming). Built from a `Dockerfile`.
> - **Container** = A running instance of an image (like an object from a class).
> - **Dockerfile** = Instructions to build the image. Like a recipe.
> - **Docker Compose** = Runs multiple containers together (app + database).

---

## 2.2 — Create the Dockerfile

> **What is a multi-stage build?** It's like building in a construction yard, then moving only the finished product to the showroom. Stage 1 installs build tools and compiles dependencies. Stage 2 copies only the output — resulting in a much smaller, cleaner image.

**📄 File: `Dockerfile`**
```dockerfile
# ═══════════════════════════════════════════════════════════════════
# STAGE 1: BUILDER
# This stage installs all Python dependencies.
# We do this separately so the final image doesn't include
# pip, compilers, or build tools — making it smaller and more secure.
# ═══════════════════════════════════════════════════════════════════
FROM python:3.11-slim AS builder

# Set working directory inside the container
WORKDIR /build

# Copy ONLY the requirements file first
# Why? Docker caches each step. If requirements.txt hasn't changed,
# Docker skips this step on rebuild — saving time.
COPY app/requirements.txt .

# Install Python packages into a separate directory (/install)
# so we can copy JUST the packages to the final image
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# ═══════════════════════════════════════════════════════════════════
# STAGE 2: PRODUCTION
# This is the actual image that runs. It only contains:
# - Python runtime
# - Our installed packages (copied from builder)
# - Our application code
# No build tools, no pip, no cache — small and secure.
# ═══════════════════════════════════════════════════════════════════
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy installed packages from the builder stage
COPY --from=builder /install /usr/local

# Copy our application code
COPY app/ .

# The app listens on port 8000
EXPOSE 8000

# Run as non-root user for security
# (In production, you should never run as root)
USER nobody

# Start the application
# --host 0.0.0.0 means "listen on all network interfaces"
# (required for Docker — otherwise the app only listens on localhost
#  inside the container, which is unreachable from outside)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**📄 File: `.dockerignore`**
```
# Don't copy these into the Docker image (saves space and build time)
.git
.github
.gitignore
__pycache__
*.pyc
*.pyo
.venv
venv
terraform
helm
kubernetes
argocd
loadtest
monitoring
tests
*.md
.dockerignore
Dockerfile
docker-compose.yml
kind-cluster.yaml
Makefile
```

---

## 2.3 — Create Docker Compose

> **What is Docker Compose?** It lets you run multiple containers with one command. Our app needs two containers: one for the Python API, one for PostgreSQL. Docker Compose manages both, connects them on a private network, and handles startup order.

**📄 File: `docker-compose.yml`**
```yaml
# Docker Compose file — defines our local development environment
# Run with: docker compose up --build

services:
  # ─────────────────────────────────────────────────────
  # PostgreSQL Database
  # This is the same PostgreSQL you work with at work,
  # just running inside a container instead of on a server.
  # ─────────────────────────────────────────────────────
  db:
    image: postgres:16                    # Official PostgreSQL 16 image
    container_name: platform-db
    environment:
      POSTGRES_USER: devops               # Database username
      POSTGRES_PASSWORD: devops123        # Database password
      POSTGRES_DB: platform               # Database name to create
    ports:
      - "5432:5432"                       # Expose on localhost:5432
    volumes:
      - pgdata:/var/lib/postgresql/data   # Persist data (survives container restart)
    healthcheck:
      # Docker will run this command every 10s to check if PostgreSQL is ready
      # Similar to: tnsping or pg_isready
      test: ["CMD-SHELL", "pg_isready -U devops -d platform"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 30s                   # Give PostgreSQL 30s to start up

  # ─────────────────────────────────────────────────────
  # Our FastAPI Application
  # ─────────────────────────────────────────────────────
  app:
    build:
      context: .                          # Build using the Dockerfile in current dir
      dockerfile: Dockerfile
    container_name: platform-app
    ports:
      - "8000:8000"                       # Access the API at http://localhost:8000
    environment:
      # This tells our app how to connect to PostgreSQL
      # Notice the hostname is "db" — that's the service name above.
      # Docker Compose creates a private network where containers
      # can reach each other by service name.
      DATABASE_URL: postgresql://devops:devops123@db:5432/platform
    depends_on:
      db:
        condition: service_healthy         # Wait for PostgreSQL to be ready first
    restart: unless-stopped                # Auto-restart if the app crashes

# Named volume — persists data even when containers are destroyed
volumes:
  pgdata:
    name: devops-platform-pgdata
```

---

## 2.4 — Build and Run!

Now the exciting part — let's see it work:

```powershell
cd C:\Users\USER\Documents\Projects\database-platform

# Build the Docker image and start both containers
docker compose up --build
```

**What you should see (first run takes 2-3 minutes):**
```
[+] Building 45.2s (12/12) FINISHED
 => [builder 1/3] FROM python:3.11-slim
 => [builder 2/3] COPY app/requirements.txt .
 => [builder 3/3] RUN pip install ...
 => [stage-1 1/3] FROM python:3.11-slim
 => ...
[+] Running 3/3
 ✔ Network database-platform_default   Created
 ✔ Container platform-db               Healthy
 ✔ Container platform-app              Started
platform-app  | INFO:     Started server process [1]
platform-app  | INFO:     Uvicorn running on http://0.0.0.0:8000
platform-app  | 🚀 Starting DevOps Database Platform...
platform-app  | ✅ Database tables created/verified
```

> [!TIP]
> **If you see errors**, check the [Troubleshooting Guide](#troubleshooting-guide) at the bottom of this document.

---

## 2.5 — Test the Application

**Open your browser and go to:** http://localhost:8000/docs

You should see the **Swagger UI** — an interactive API documentation page. This is auto-generated by FastAPI.

**Let's test each endpoint:**

> [!NOTE]
> In **Windows PowerShell 5.1**, `curl` is an alias for `Invoke-WebRequest`, which rejects flags like `-X`, `-H`, and `-d`. The examples below use `curl.exe` for simple GETs and `Invoke-RestMethod` for JSON POSTs so they work cleanly out of the box.

### Test 1: Health Check
```powershell
# Open a NEW PowerShell window (keep the docker one running)
curl.exe http://localhost:8000/healthz
```
**Expected output:**
```json
{"status":"healthy","database":"connected","version":"PostgreSQL 16.x ..."}
```

### Test 2: Create a Server
```powershell
$body = @{
  hostname       = "db-prod-01"
  engine         = "postgresql"
  engine_version = "16.4"
  environment    = "production"
  region         = "ap-south-1"
  cpu_cores      = 8
  memory_gb      = 32
  storage_gb     = 500
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/servers -ContentType "application/json" -Body $body
```

**Expected output:**
```json
{
  "id": 1,
  "hostname": "db-prod-01",
  "engine": "postgresql",
  "engine_version": "16.4",
  "environment": "production",
  ...
}
```

### Test 3: Create More Servers
```powershell
# Staging Oracle server
$oracle = @{
  hostname       = "db-stg-oracle-01"
  engine         = "oracle"
  engine_version = "19c"
  environment    = "staging"
  region         = "us-east-1"
  cpu_cores      = 4
  memory_gb      = 16
  storage_gb     = 200
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/servers -ContentType "application/json" -Body $oracle

# Production Aurora PostgreSQL
$aurora = @{
  hostname       = "aurora-prod-cluster"
  engine         = "aurora-postgresql"
  engine_version = "15.4"
  environment    = "production"
  region         = "ap-south-1"
  cpu_cores      = 16
  memory_gb      = 64
  storage_gb     = 1000
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/servers -ContentType "application/json" -Body $aurora
```

### Test 4: List All Servers
```powershell
curl.exe http://localhost:8000/api/v1/servers
```

### Test 5: View Statistics
```powershell
curl.exe http://localhost:8000/api/v1/stats
```

### Test 6: Check Prometheus Metrics
```powershell
curl.exe http://localhost:8000/metrics
```
**Expected output (you'll see lots of text like this):**
```
# HELP http_requests_total Total number of HTTP requests
# TYPE http_requests_total counter
http_requests_total{handler="/api/v1/servers",method="GET",status="2xx"} 1.0
http_requests_total{handler="/healthz",method="GET",status="2xx"} 2.0
# HELP db_connections_active Number of active database connections
# TYPE db_connections_active gauge
db_connections_active 1.0
```

**🎉 If you see all of this working — congratulations! You have a working app with a real database and Prometheus metrics!**

---

## 2.6 — Useful Docker Commands (Reference)

```powershell
# Stop all containers (press Ctrl+C in the docker terminal, or run):
docker compose down

# Stop AND delete the database data:
docker compose down -v

# See running containers:
docker ps

# See logs for a specific container:
docker logs platform-app
docker logs platform-db

# Open a shell INSIDE the PostgreSQL container:
docker exec -it platform-db psql -U devops -d platform
# Now you can run SQL! Try: SELECT * FROM servers;
# Type \q to exit

# See how much space Docker is using:
docker system df

# Rebuild after code changes:
docker compose up --build
```

---

## ✅ Phase 2 Checkpoint

You should now have:
- ✅ Docker building successfully
- ✅ App running at http://localhost:8000
- ✅ Swagger UI at http://localhost:8000/docs
- ✅ Health check returning "healthy"
- ✅ CRUD operations working (create/read/update/delete servers)
- ✅ Prometheus metrics at http://localhost:8000/metrics

**Commit your progress:**
```powershell
docker compose down
git add -A
git commit -m "feat: add Docker and Docker Compose for local development"
git push origin main
```

---
---

# Phase 3: Infrastructure as Code with Terraform (Saturday, 14:00 - 15:30)

> **🎯 Goal:** Use Terraform to provision infrastructure as code. We'll use Terraform's Docker provider to manage our PostgreSQL container — proving you can write HCL (Terraform's language) without needing an AWS account.

---

## 3.1 — What is Terraform? (The Honest Explanation)

> Think of how you create databases at work:
> 1. You open the AWS Console (or SSH into a server)
> 2. You click buttons or run commands
> 3. You hope you remember what you did
>
> **Terraform flips this:**
> 1. You write a text file describing what infrastructure you WANT
> 2. You run `terraform apply`
> 3. Terraform creates/modifies/deletes resources to match your file
> 4. The file IS your documentation — it's in Git, reviewable, repeatable
>
> **Key terms:**
> - **Provider** = A plugin that talks to a platform (AWS, Azure, Docker, etc.)
> - **Resource** = Something you want to create (a database, a server, a network)
> - **State** = Terraform's memory — it remembers what it created so it can update/delete later
> - **Plan** = A preview of what Terraform WILL do (before it does it)
> - **Apply** = Actually create/change the infrastructure
> - **HCL** = HashiCorp Configuration Language — Terraform's file format (not JSON, not YAML)

---

## 3.2 — Terraform Configuration Files

**📄 File: `terraform/providers.tf`**
```hcl
# ═══════════════════════════════════════════════════════════════════
# PROVIDERS — tell Terraform which platforms we're managing
#
# We're using the Docker provider, which lets Terraform manage
# Docker containers, networks, and volumes — just like the AWS
# provider manages EC2, RDS, etc.
# ═══════════════════════════════════════════════════════════════════

terraform {
  # Minimum Terraform version required
  required_version = ">= 1.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"    # The Docker provider
      version = "~> 3.0"                # Any 3.x version
    }
  }
}

# Configure the Docker provider
# No special config needed — it connects to your local Docker
provider "docker" {}
```

**📄 File: `terraform/variables.tf`**
```hcl
# ═══════════════════════════════════════════════════════════════════
# VARIABLES — these are like parameters in a CloudFormation template.
# You define them here and provide values in terraform.tfvars
#
# This lets you use the SAME Terraform code for dev, staging, prod
# by just changing the variable values.
# ═══════════════════════════════════════════════════════════════════

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "db_user" {
  description = "PostgreSQL database username"
  type        = string
  default     = "devops"
}

variable "db_password" {
  description = "PostgreSQL database password"
  type        = string
  sensitive   = true     # Terraform won't show this value in output
  default     = "devops123"
}

variable "db_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "platform"
}

variable "db_port" {
  description = "External port for PostgreSQL"
  type        = number
  default     = 5433     # Using 5433 to avoid conflict with Docker Compose's 5432
}

variable "postgres_version" {
  description = "PostgreSQL Docker image version"
  type        = string
  default     = "16"
}
```

**📄 File: `terraform/main.tf`**
```hcl
# ═══════════════════════════════════════════════════════════════════
# MAIN — the actual infrastructure we're creating
#
# This creates:
# 1. A Docker network (like a VPC in AWS)
# 2. A Docker volume (like an EBS volume — persistent storage)
# 3. A PostgreSQL container (like an RDS instance)
#
# If you were doing this in AWS, you'd replace docker_container
# with aws_db_instance — the STRUCTURE is identical.
# ═══════════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────
# NETWORK — isolates our containers (like a VPC)
# ─────────────────────────────────────────────────────
resource "docker_network" "platform_network" {
  name = "devops-platform-${var.environment}-net"

  # Labels help identify resources later (like AWS tags)
  labels {
    label = "project"
    value = "devops-platform"
  }
  labels {
    label = "environment"
    value = var.environment
  }
}

# ─────────────────────────────────────────────────────
# VOLUME — persistent storage for PostgreSQL data
# Without this, data is lost when the container restarts.
# Think of it as an EBS volume attached to an RDS instance.
# ─────────────────────────────────────────────────────
resource "docker_volume" "pg_data" {
  name = "devops-platform-${var.environment}-pgdata"

  labels {
    label = "project"
    value = "devops-platform"
  }
}

# ─────────────────────────────────────────────────────
# POSTGRESQL IMAGE — pull the Docker image
# ─────────────────────────────────────────────────────
resource "docker_image" "postgres" {
  name         = "postgres:${var.postgres_version}"
  keep_locally = true     # Don't delete the image when we terraform destroy
}

# ─────────────────────────────────────────────────────
# POSTGRESQL CONTAINER — our database "instance"
#
# This is equivalent to:
#   aws_db_instance in AWS
#   azurerm_postgresql_server in Azure
#
# Same concept, different provider.
# ─────────────────────────────────────────────────────
resource "docker_container" "postgres" {
  name  = "platform-db-${var.environment}"
  image = docker_image.postgres.image_id

  # Environment variables (like RDS parameter group settings)
  env = [
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}",
    "POSTGRES_DB=${var.db_name}",
  ]

  # Port mapping — expose PostgreSQL on the specified port
  ports {
    internal = 5432
    external = var.db_port
  }

  # Mount the persistent volume
  volumes {
    volume_name    = docker_volume.pg_data.name
    container_path = "/var/lib/postgresql/data"
  }

  # Connect to our network
  networks_advanced {
    name = docker_network.platform_network.name
  }

  # Health check — Terraform will wait for this to pass
  healthcheck {
    test     = ["CMD-SHELL", "pg_isready -U ${var.db_user}"]
    interval = "10s"
    timeout  = "5s"
    retries  = 5
  }

  # Restart policy
  restart = "unless-stopped"

  # Labels (like AWS tags)
  labels {
    label = "project"
    value = "devops-platform"
  }
  labels {
    label = "environment"
    value = var.environment
  }

  # Ensure the container is always running
  must_run = true
}
```

**📄 File: `terraform/outputs.tf`**
```hcl
# ═══════════════════════════════════════════════════════════════════
# OUTPUTS — display useful information after terraform apply
# Like "echo" statements that show what was created.
# ═══════════════════════════════════════════════════════════════════

output "database_connection_string" {
  description = "Connection string for the PostgreSQL database"
  value       = "postgresql://${var.db_user}:****@localhost:${var.db_port}/${var.db_name}"
}

output "container_name" {
  description = "Name of the PostgreSQL container"
  value       = docker_container.postgres.name
}

output "network_name" {
  description = "Name of the Docker network"
  value       = docker_network.platform_network.name
}

output "environment" {
  description = "Environment this infrastructure belongs to"
  value       = var.environment
}
```

**📄 File: `terraform/terraform.tfvars`**
```hcl
# ═══════════════════════════════════════════════════════════════════
# VARIABLE VALUES — these override the defaults in variables.tf
#
# In a real project, you'd have:
#   terraform.tfvars       → shared defaults
#   dev.tfvars             → dev-specific values
#   staging.tfvars         → staging-specific values  
#   prod.tfvars            → production values
#
# Then run: terraform apply -var-file="prod.tfvars"
# ═══════════════════════════════════════════════════════════════════

environment      = "dev"
db_user          = "devops"
db_password      = "devops123"
db_name          = "platform"
db_port          = 5433
postgres_version = "16"
```

---

## 3.3 — Run Terraform

> **Make sure Docker Compose is stopped first** (to free port 5432):
> ```powershell
> docker compose down
> ```

```powershell
cd C:\Users\USER\Documents\Projects\database-platform\terraform

# Step 1: Initialize Terraform (downloads the Docker provider)
terraform init
```

**Expected output:**
```
Initializing the backend...
Initializing provider plugins...
- Finding kreuzwerker/docker versions matching "~> 3.0"...
- Installing kreuzwerker/docker v3.0.x...
Terraform has been successfully initialized!
```

```powershell
# Step 2: Preview what Terraform will do (DRY RUN — nothing is created yet)
terraform plan
```

**Expected output:**
```
Terraform will perform the following actions:

  # docker_container.postgres will be created
  + resource "docker_container" "postgres" {
      + name  = "platform-db-dev"
      + image = (known after apply)
      ...
    }

  # docker_image.postgres will be created
  # docker_network.platform_network will be created  
  # docker_volume.pg_data will be created

Plan: 4 to add, 0 to change, 0 to destroy.
```

> [!TIP]
> **`terraform plan` is your best friend.** Always run it before `apply`. It shows you EXACTLY what will be created, changed, or destroyed. Never skip this step.

```powershell
# Step 3: Apply — actually create the infrastructure
terraform apply
```

Terraform will show the plan again and ask: `Do you want to perform these actions?`

**Type `yes` and press Enter.**

**Expected output:**
```
docker_network.platform_network: Creating...
docker_volume.pg_data: Creating...
docker_image.postgres: Creating...
docker_network.platform_network: Creation complete after 1s
docker_volume.pg_data: Creation complete after 0s
docker_image.postgres: Creation complete after 15s
docker_container.postgres: Creating...
docker_container.postgres: Creation complete after 5s

Apply complete! Resources: 4 added, 0 changed, 0 destroyed.

Outputs:

container_name = "platform-db-dev"
database_connection_string = "postgresql://devops:****@localhost:5433/platform"
environment = "dev"
network_name = "devops-platform-dev-net"
```

**Verify it worked:**
```powershell
# You should see the container running
docker ps
```

**Expected:**
```
CONTAINER ID   IMAGE         STATUS                  NAMES
abc123def456   postgres:16   Up 30s (healthy)        platform-db-dev
```

**Connect to the database:**
```powershell
docker exec -it platform-db-dev psql -U devops -d platform
```

**In psql, try:**
```sql
SELECT version();
\q
```

---

## 3.4 — Terraform Lifecycle Commands (Reference)

```powershell
# See what Terraform is currently managing:
terraform state list

# See details of a specific resource:
terraform state show docker_container.postgres

# Destroy everything Terraform created:
terraform destroy
# Type "yes" when prompted

# Re-create everything:
terraform apply
```

> [!IMPORTANT]
> **Run `terraform destroy` now** before moving to Phase 4. We'll run PostgreSQL inside Kubernetes next, so we don't need this standalone container anymore.

```powershell
terraform destroy
# Type "yes"
```

---

## ✅ Phase 3 Checkpoint

You should now understand:
- ✅ How to write Terraform HCL files (providers, resources, variables, outputs)
- ✅ The `init → plan → apply → destroy` workflow
- ✅ How variables and tfvars work
- ✅ That Terraform can manage ANY platform (Docker, AWS, Azure) — same workflow

**Commit your progress:**
```powershell
cd C:\Users\USER\Documents\Projects\database-platform
git add -A
git commit -m "feat: add Terraform IaC for PostgreSQL infrastructure"
git push origin main
```

---
---

# Phase 4: Deploy to Kubernetes with Helm (Saturday, 15:30 - 18:30)

> **🎯 Goal:** Create a local Kubernetes cluster and deploy your app + PostgreSQL using Helm charts. This is the BIG phase — take your time.

---

## 4.1 — What is Kubernetes? (The Honest Explanation)

> You know how Docker runs ONE container? What if you need to run 50 containers across 10 servers, keep them running if they crash, scale them up during traffic, and route traffic between them?
>
> **You need an orchestrator — that's Kubernetes (K8s).**
>
> Think of it this way:
> - **Docker** = Can run a single train car
> - **Kubernetes** = Runs the entire railway system — schedules trains, manages tracks, handles breakdowns, adds more trains during rush hour
>
> **Key concepts (you'll learn by doing):**
> | Concept | What It Is | Analogy |
> |---|---|---|
> | **Cluster** | A group of machines running K8s | A fleet of servers |
> | **Node** | One machine in the cluster | One server |
> | **Pod** | The smallest unit — wraps 1+ containers | A process running on a server |
> | **Deployment** | Manages pods — ensures X copies are always running | An auto-scaling group |
> | **Service** | A stable network address for a set of pods | A load balancer / DNS entry |
> | **StatefulSet** | Like a Deployment but for databases (preserves data) | RDS — persistent, ordered |
> | **ConfigMap** | Config stored in K8s (not in the container) | Parameter group / env vars |
> | **Secret** | Like ConfigMap but for sensitive data | Encrypted credentials |
> | **HPA** | Auto-scales pods based on CPU/memory | Auto Scaling Group |
> | **Namespace** | Logical grouping (like folders for resources) | AWS Account / schema |

---

## 4.2 — What is Helm?

> Writing Kubernetes YAML manually is tedious — you need a Deployment YAML, Service YAML, ConfigMap YAML, Secret YAML... all with repeated values (image name, labels, ports).
>
> **Helm is a templating engine + package manager:**
> - You write YAML templates with `{{ .Values.xxx }}` placeholders
> - You define values in a `values.yaml` file
> - `helm install` renders the templates with your values and applies them to K8s
>
> Think of it as: Helm is to Kubernetes what CloudFormation templates are to AWS.

---

## 4.3 — Create the Kind Cluster

**📄 File: `kind-cluster.yaml`**
```yaml
# Kind cluster configuration
# This creates a 3-node cluster inside Docker containers:
#   - 1 control-plane node (the brain of K8s)
#   - 2 worker nodes (where your apps actually run)
#
# extraPortMappings: maps ports from the cluster to your localhost
# so you can access apps from your browser.

kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
    extraPortMappings:
      # App will be accessible at http://localhost:30080
      - containerPort: 30080
        hostPort: 30080
        protocol: TCP
      # Grafana will be at http://localhost:30090
      - containerPort: 30090
        hostPort: 30090
        protocol: TCP
      # ArgoCD will be at https://localhost:30100
      - containerPort: 30100
        hostPort: 30100
        protocol: TCP
  - role: worker
  - role: worker
```

**Create the cluster:**
```powershell
cd C:\Users\USER\Documents\Projects\database-platform

kind create cluster --config kind-cluster.yaml --name devops-lab
```

**Expected output (takes 1-3 minutes):**
```
Creating cluster "devops-lab" ...
 ✓ Ensuring node image (kindest/node:v1.31.x) 🖼
 ✓ Preparing nodes 📦 📦 📦
 ✓ Writing configuration 📝
 ✓ Starting control-plane 🕹️
 ✓ Installing CNI 🔌
 ✓ Installing StorageClass 💾
 ✓ Joining worker nodes 🚜
Set kubectl context to "kind-devops-lab"
```

**Verify the cluster:**
```powershell
kubectl get nodes
```

**Expected output:**
```
NAME                       STATUS   ROLES           AGE   VERSION
devops-lab-control-plane   Ready    control-plane   60s   v1.31.x
devops-lab-worker          Ready    <none>          30s   v1.31.x
devops-lab-worker2         Ready    <none>          30s   v1.31.x
```

**🎉 You now have a running Kubernetes cluster!**

> [!WARNING]
> If `kind create cluster` fails with memory errors, open Docker Desktop → Settings → Resources and increase Memory to 8 GB+.

**Install `metrics-server` (required for HPA):**

> Kind does not include `metrics-server` by default. Without it, `kubectl get hpa` shows `<unknown>/70%` and never auto-scales. On Kind, `metrics-server` also needs `--kubelet-insecure-tls` because Kind uses self-signed kubelet certs.

```powershell
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# Patch metrics-server to accept Kind's self-signed kubelet certificates
kubectl patch deployment metrics-server -n kube-system --type='json' `
  -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

# Wait until metrics-server is ready
kubectl rollout status deployment/metrics-server -n kube-system
```

---

## 4.4 — Load Your Docker Image into Kind

> Kind runs Kubernetes inside Docker containers. It has its own image registry. We need to load our app image into Kind so Kubernetes can use it.

```powershell
# Build the image
docker build -t devops-platform:v1 .

# Load it into the Kind cluster
kind load docker-image devops-platform:v1 --name devops-lab
```

**Expected output:**
```
Image: "devops-platform:v1" with ID "sha256:abc123..." not yet present on node "devops-lab-control-plane", loading...
Image: "devops-platform:v1" with ID "sha256:abc123..." not yet present on node "devops-lab-worker", loading...
Image: "devops-platform:v1" with ID "sha256:abc123..." not yet present on node "devops-lab-worker2", loading...
```

---

## 4.5 — Create the Helm Chart

**📄 File: `helm/devops-platform/Chart.yaml`**
```yaml
# Chart metadata — describes this Helm package
apiVersion: v2
name: devops-platform
description: Database server inventory platform with full observability
type: application
version: 1.0.0        # Chart version (changes when you modify the chart)
appVersion: "1.0.0"   # App version (changes when you modify the app code)
```

**📄 File: `helm/devops-platform/values.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# VALUES — all configurable parameters for this Helm chart
#
# Think of this as a parameter file. The templates reference these
# values using {{ .Values.xxx }} syntax.
#
# You can override these with:
#   helm install myapp ./chart -f custom-values.yaml
#   helm install myapp ./chart --set app.replicas=5
# ═══════════════════════════════════════════════════════════════════

# --- Application Settings ---
app:
  name: devops-platform
  image:
    repository: devops-platform    # Docker image name
    tag: v1                        # Docker image tag
    pullPolicy: IfNotPresent       # Don't pull from registry if image exists locally
  replicas: 2                      # Used when autoscaling.enabled is false
  port: 8000                       # Port the app listens on

  # Resource limits — how much CPU/memory each pod can use
  # This is like setting resource limits in cgroups or Oracle SGA/PGA
  resources:
    requests:                      # Minimum guaranteed resources
      cpu: 100m                    # 100 millicores = 0.1 CPU core
      memory: 128Mi                # 128 megabytes
    limits:                        # Maximum allowed resources
      cpu: 500m                    # 0.5 CPU core
      memory: 256Mi                # 256 megabytes

  # Horizontal Pod Autoscaler settings
  autoscaling:
    enabled: true
    minReplicas: 2                 # Never go below 2 pods
    maxReplicas: 10                # Never go above 10 pods
    targetCPUPercent: 70           # Add pods when CPU > 70%

  # Health check settings
  healthcheck:
    liveness:
      path: /healthz
      initialDelaySeconds: 15      # Wait 15s before first check (app needs to start)
      periodSeconds: 10            # Check every 10s
    readiness:
      path: /readyz
      initialDelaySeconds: 5       # Check sooner for readiness
      periodSeconds: 5

# --- PostgreSQL Settings ---
postgres:
  name: platform-postgres
  image:
    repository: postgres
    tag: "16"
  port: 5432
  database: platform
  user: devops
  password: devops123              # In production, use K8s Secrets from a vault!
  storage:
    size: 1Gi                      # 1 gigabyte persistent volume
  resources:
    requests:
      cpu: 100m
      memory: 256Mi
    limits:
      cpu: 500m
      memory: 512Mi

# --- Service Settings ---
service:
  type: NodePort                   # Expose outside the cluster via a port on the node
  nodePort: 30080                  # Access at http://localhost:30080
```

**📄 File: `helm/devops-platform/templates/_helpers.tpl`**
```yaml
{{/*
Helper templates — reusable snippets.
These generate consistent labels and names across all resources.
*/}}

{{- define "devops-platform.name" -}}
{{ .Values.app.name }}
{{- end }}

{{- define "devops-platform.labels" -}}
app.kubernetes.io/name: {{ .Values.app.name }}
app.kubernetes.io/version: {{ .Chart.AppVersion }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- define "devops-platform.selectorLabels" -}}
app: {{ .Values.app.name }}
{{- end }}
```

**📄 File: `helm/devops-platform/templates/secret.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# SECRET — stores sensitive data (passwords, API keys)
#
# What is a Secret?
# Like a ConfigMap, but the values are base64-encoded.
# In production, you'd use a tool like HashiCorp Vault or
# AWS Secrets Manager to inject these automatically.
# ═══════════════════════════════════════════════════════════════════
apiVersion: v1
kind: Secret
metadata:
  name: {{ .Values.app.name }}-db-secret
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
type: Opaque
data:
  # base64-encoded values
  # echo -n 'devops' | base64 → ZGV2b3Bz
  # echo -n 'devops123' | base64 → ZGV2b3BzMTIz
  POSTGRES_USER: {{ .Values.postgres.user | b64enc }}
  POSTGRES_PASSWORD: {{ .Values.postgres.password | b64enc }}
  DATABASE_URL: {{ printf "postgresql://%s:%s@%s:%d/%s" .Values.postgres.user .Values.postgres.password .Values.postgres.name (.Values.postgres.port | int) .Values.postgres.database | b64enc }}
```

**📄 File: `helm/devops-platform/templates/configmap.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# CONFIGMAP — stores non-sensitive configuration
#
# What is a ConfigMap?
# It's like environment variables, but managed by Kubernetes.
# If you need to change a config value, you update the ConfigMap
# and restart the pods — no need to rebuild the Docker image.
# ═══════════════════════════════════════════════════════════════════
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Values.app.name }}-config
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
data:
  APP_NAME: {{ .Values.app.name }}
  APP_PORT: "{{ .Values.app.port }}"
  DB_HOST: {{ .Values.postgres.name }}
  DB_PORT: "{{ .Values.postgres.port }}"
  DB_NAME: {{ .Values.postgres.database }}
  LOG_LEVEL: "INFO"
```

**📄 File: `helm/devops-platform/templates/postgres-service.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# POSTGRESQL SERVICE
#
# What is a Service?
# Pods get random IP addresses that change when they restart.
# A Service gives pods a stable DNS name.
#
# Other pods can reach PostgreSQL at: platform-postgres:5432
# (using the service name as the hostname)
# This is like a DNS entry or a TNS alias.
# ═══════════════════════════════════════════════════════════════════
apiVersion: v1
kind: Service
metadata:
  name: {{ .Values.postgres.name }}
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
    component: database
spec:
  # ClusterIP = only accessible from inside the cluster
  # (you don't want your database exposed to the internet!)
  type: ClusterIP
  ports:
    - port: {{ .Values.postgres.port }}
      targetPort: {{ .Values.postgres.port }}
      protocol: TCP
  selector:
    app: {{ .Values.postgres.name }}
```

**📄 File: `helm/devops-platform/templates/postgres-statefulset.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# POSTGRESQL STATEFULSET
#
# What is a StatefulSet? (vs a Deployment)
# 
# A Deployment creates pods that are interchangeable — pod-1 and pod-2
# are identical. If one dies, a new one takes its place. Great for apps.
#
# A StatefulSet creates pods with IDENTITY — each pod gets:
# - A stable hostname (postgres-0, postgres-1)
# - Its own persistent volume (data survives restarts)
# - Ordered startup (postgres-0 starts before postgres-1)
#
# Databases MUST use StatefulSets because they need persistent storage
# and stable network identities (think Oracle RAC nodes).
# ═══════════════════════════════════════════════════════════════════
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: {{ .Values.postgres.name }}
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
    component: database
spec:
  serviceName: {{ .Values.postgres.name }}
  replicas: 1                            # Single PostgreSQL instance
  selector:
    matchLabels:
      app: {{ .Values.postgres.name }}
  template:
    metadata:
      labels:
        app: {{ .Values.postgres.name }}
    spec:
      containers:
        - name: postgres
          image: "{{ .Values.postgres.image.repository }}:{{ .Values.postgres.image.tag }}"
          ports:
            - containerPort: {{ .Values.postgres.port }}
          env:
            - name: POSTGRES_USER
              valueFrom:
                secretKeyRef:
                  name: {{ .Values.app.name }}-db-secret
                  key: POSTGRES_USER
            - name: POSTGRES_PASSWORD
              valueFrom:
                secretKeyRef:
                  name: {{ .Values.app.name }}-db-secret
                  key: POSTGRES_PASSWORD
            - name: POSTGRES_DB
              value: {{ .Values.postgres.database }}
            - name: PGDATA
              value: /var/lib/postgresql/data/pgdata
          volumeMounts:
            - name: postgres-data
              mountPath: /var/lib/postgresql/data
          resources:
            requests:
              cpu: {{ .Values.postgres.resources.requests.cpu }}
              memory: {{ .Values.postgres.resources.requests.memory }}
            limits:
              cpu: {{ .Values.postgres.resources.limits.cpu }}
              memory: {{ .Values.postgres.resources.limits.memory }}
          # Liveness: is PostgreSQL process alive?
          livenessProbe:
            exec:
              command:
                - pg_isready
                - -U
                - {{ .Values.postgres.user }}
            initialDelaySeconds: 30
            periodSeconds: 10
          # Readiness: can PostgreSQL accept connections?
          readinessProbe:
            exec:
              command:
                - pg_isready
                - -U
                - {{ .Values.postgres.user }}
            initialDelaySeconds: 5
            periodSeconds: 5

  # PersistentVolumeClaim template — requests storage from the cluster
  # Kind provides a default StorageClass that creates local volumes
  volumeClaimTemplates:
    - metadata:
        name: postgres-data
      spec:
        accessModes: ["ReadWriteOnce"]    # Only one pod can write at a time
        resources:
          requests:
            storage: {{ .Values.postgres.storage.size }}
```

**📄 File: `helm/devops-platform/templates/deployment.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# APP DEPLOYMENT
#
# What is a Deployment?
# It manages your app pods. You tell it "I want 2 replicas" and K8s
# ensures 2 copies of your app are ALWAYS running.
# If one crashes → K8s starts a replacement automatically.
# If you push a new image → K8s does a rolling update (zero downtime).
# ═══════════════════════════════════════════════════════════════════
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Values.app.name }}
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
spec:
  {{- if not .Values.app.autoscaling.enabled }}
  replicas: {{ .Values.app.replicas }}
  {{- end }}
  selector:
    matchLabels:
      {{- include "devops-platform.selectorLabels" . | nindent 6 }}

  # Rolling update strategy — zero downtime deployments
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0            # Never take down a pod before a new one is ready
      maxSurge: 1                  # Create 1 new pod, then remove 1 old pod

  template:
    metadata:
      labels:
        {{- include "devops-platform.selectorLabels" . | nindent 8 }}
      annotations:
        # Prometheus will auto-discover and scrape this pod's metrics
        prometheus.io/scrape: "true"
        prometheus.io/port: "{{ .Values.app.port }}"
        prometheus.io/path: "/metrics"
    spec:
      containers:
        - name: {{ .Values.app.name }}
          image: "{{ .Values.app.image.repository }}:{{ .Values.app.image.tag }}"
          imagePullPolicy: {{ .Values.app.image.pullPolicy }}
          ports:
            - containerPort: {{ .Values.app.port }}
              protocol: TCP

          # Load non-sensitive config from the ConfigMap
          envFrom:
            - configMapRef:
                name: {{ .Values.app.name }}-config

          # Get the database URL from the Secret
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: {{ .Values.app.name }}-db-secret
                  key: DATABASE_URL

          # Resource limits
          resources:
            requests:
              cpu: {{ .Values.app.resources.requests.cpu }}
              memory: {{ .Values.app.resources.requests.memory }}
            limits:
              cpu: {{ .Values.app.resources.limits.cpu }}
              memory: {{ .Values.app.resources.limits.memory }}

          # Liveness probe — "Is the app alive?"
          # If this fails 3 times, K8s RESTARTS the pod
          livenessProbe:
            httpGet:
              path: {{ .Values.app.healthcheck.liveness.path }}
              port: {{ .Values.app.port }}
            initialDelaySeconds: {{ .Values.app.healthcheck.liveness.initialDelaySeconds }}
            periodSeconds: {{ .Values.app.healthcheck.liveness.periodSeconds }}
            failureThreshold: 3

          # Readiness probe — "Can the app handle traffic?"
          # If this fails, K8s STOPS routing traffic to this pod
          readinessProbe:
            httpGet:
              path: {{ .Values.app.healthcheck.readiness.path }}
              port: {{ .Values.app.port }}
            initialDelaySeconds: {{ .Values.app.healthcheck.readiness.initialDelaySeconds }}
            periodSeconds: {{ .Values.app.healthcheck.readiness.periodSeconds }}
            failureThreshold: 3
```

**📄 File: `helm/devops-platform/templates/service.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# APP SERVICE
#
# This creates a stable network endpoint for the app.
# NodePort type means: accessible from outside the cluster
# at http://localhost:30080
# ═══════════════════════════════════════════════════════════════════
apiVersion: v1
kind: Service
metadata:
  name: {{ .Values.app.name }}
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
spec:
  type: {{ .Values.service.type }}
  ports:
    - name: http                         # Named so ServiceMonitor can target port: http
      port: 80                           # Internal cluster port
      targetPort: {{ .Values.app.port }} # Route to the app's port
      nodePort: {{ .Values.service.nodePort }}  # External access port
      protocol: TCP
  selector:
    {{- include "devops-platform.selectorLabels" . | nindent 4 }}
```

**📄 File: `helm/devops-platform/templates/hpa.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# HORIZONTAL POD AUTOSCALER (HPA)
#
# What is HPA?
# It watches your pods' CPU/memory usage. When usage exceeds a
# threshold, it automatically creates MORE pods. When usage drops,
# it removes pods.
#
# This is like AWS Auto Scaling Groups but for Kubernetes pods.
#
# Example:
#   Normal traffic → 2 pods (70% CPU)
#   Traffic spike  → CPU goes to 90% → HPA adds pods → 5 pods (60% CPU)
#   Traffic drops  → CPU goes to 30% → HPA removes pods → back to 2
# ═══════════════════════════════════════════════════════════════════
{{- if .Values.app.autoscaling.enabled }}
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: {{ .Values.app.name }}-hpa
  labels:
    {{- include "devops-platform.labels" . | nindent 4 }}
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: {{ .Values.app.name }}
  minReplicas: {{ .Values.app.autoscaling.minReplicas }}
  maxReplicas: {{ .Values.app.autoscaling.maxReplicas }}
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: {{ .Values.app.autoscaling.targetCPUPercent }}
{{- end }}
```

---

## 4.6 — Deploy with Helm

```powershell
cd C:\Users\USER\Documents\Projects\database-platform

# First, let's validate the Helm templates (dry run)
helm template platform helm/devops-platform
```

This prints all the rendered YAML. Scroll through it — you should see your Deployment, Service, Secret, ConfigMap, StatefulSet, and HPA manifests with actual values filled in (no more `{{ }}` placeholders).

```powershell
# Now actually deploy!
helm install platform helm/devops-platform
```

**Expected output:**
```
NAME: platform
LAST DEPLOYED: Sat Sep 19 ...
NAMESPACE: default
STATUS: deployed
REVISION: 1
```

**Watch the pods start up:**
```powershell
# This updates every 2 seconds — press Ctrl+C to stop watching
kubectl get pods -w
```

**Expected output (wait 30-60 seconds):**
```
NAME                               READY   STATUS    RESTARTS   AGE
devops-platform-6d8f9c7b4d-abc12   1/1     Running   0          45s
devops-platform-6d8f9c7b4d-def34   1/1     Running   0          45s
platform-postgres-0                1/1     Running   0          45s
```

> [!IMPORTANT]
> **Wait until ALL pods show `1/1 Running` before proceeding.** If any pod shows `CrashLoopBackOff` or `Error`, see the [Troubleshooting Guide](#troubleshooting-guide).

**Check all resources:**
```powershell
# See everything deployed
kubectl get all

# See persistent volumes (database storage)
kubectl get pvc

# See the HPA
kubectl get hpa
```

**Test the app through Kubernetes:**
```powershell
curl.exe http://localhost:30080/healthz
```

**Expected:**
```json
{"status":"healthy","database":"connected","version":"PostgreSQL 16.x ..."}
```

**Test Swagger UI:** Open http://localhost:30080/docs in your browser.

**🎉 Your app is now running on Kubernetes!**

---

## 4.7 — Useful kubectl Commands (Reference)

```powershell
# ─── Viewing Resources ───
kubectl get pods                      # List all pods
kubectl get pods -o wide              # List pods with node info
kubectl get services                  # List all services
kubectl get deployments               # List deployments
kubectl get statefulsets              # List statefulsets
kubectl get all                       # List everything

# ─── Debugging ───
kubectl describe pod <pod-name>       # Detailed info about a pod (events, errors)
kubectl logs <pod-name>               # View pod logs (like docker logs)
kubectl logs <pod-name> -f            # Follow logs in real-time
kubectl logs <pod-name> --previous    # Logs from the PREVIOUS crashed pod

# ─── Interacting ───
kubectl exec -it <pod-name> -- bash          # Shell into a pod
kubectl exec -it platform-postgres-0 -- psql -U devops -d platform  # PostgreSQL shell

# ─── Scaling ───
kubectl scale deployment devops-platform --replicas=5   # Manually scale to 5 pods

# ─── Port Forwarding (alternative to NodePort) ───
kubectl port-forward svc/devops-platform 8080:80        # Access at localhost:8080
```

---

## ✅ Phase 4 Checkpoint

You should now have:
- ✅ A 3-node Kind cluster running
- ✅ 2 app pods + 1 PostgreSQL pod running
- ✅ App accessible at http://localhost:30080
- ✅ Health checks passing
- ✅ HPA configured

**Commit and push:**
```powershell
git add -A
git commit -m "feat: add Helm chart and Kubernetes deployment"
git push origin main
```

**🎉 Congratulations — Day 1 is done! You've built an app, Dockerized it, written Terraform IaC, and deployed to Kubernetes. Take a break. You've earned it.**

---
---

# Phase 5: Monitoring with Prometheus & Grafana (Sunday, 9:00 - 11:30)

> **🎯 Goal:** Set up full observability — Prometheus to collect metrics, Grafana to visualize them, and a PostgreSQL exporter to monitor your database.

---

## 5.1 — What Are Prometheus & Grafana?

> **Prometheus** is a monitoring system. It "scrapes" (collects) metrics from your apps every 15 seconds and stores the time-series data. Think of it as a data collector.
>
> **Grafana** is a visualization tool. It connects to Prometheus and displays the metrics as beautiful dashboards with graphs, gauges, and alerts. Think of it as Oracle Enterprise Manager Cloud Control — but for everything.
>
> **How they work together:**
> ```
> Your App ──exposes──► /metrics endpoint
>                          ↑
> Prometheus ──scrapes────┘ (every 15s)
>      │
>      │ stores time-series data
>      ↓
> Grafana ──queries──► Prometheus
>      │
>      └──► Beautiful Dashboards 📊
> ```

---

## 5.2 — Install Prometheus + Grafana Stack

We'll use a pre-built Helm chart that installs everything at once:

```powershell
# Add the Prometheus community Helm repository
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts

# Update the repository index
helm repo update
```

**Expected output:**
```
"prometheus-community" has been added to your repositories
Hang tight while we grab the latest from your chart repositories...
Update Complete. ⎈Happy Helming!⎈
```

```powershell
# Install the kube-prometheus-stack
# This installs: Prometheus + Grafana + AlertManager + node-exporter + kube-state-metrics
helm install monitoring prometheus-community/kube-prometheus-stack `
  --namespace monitoring `
  --create-namespace `
  --set grafana.service.type=NodePort `
  --set grafana.service.nodePort=30090 `
  --set grafana.adminPassword=admin123
```

**This takes 2-3 minutes.** Wait for it to complete.

**Verify everything is running:**
```powershell
kubectl get pods -n monitoring
```

**Expected output (wait until all show Running):**
```
NAME                                                        READY   STATUS    AGE
alertmanager-monitoring-kube-prometheus-alertmanager-0       2/2     Running   60s
monitoring-grafana-xxxxx-xxxxx                              3/3     Running   60s
monitoring-kube-prometheus-operator-xxxxx-xxxxx             1/1     Running   60s
monitoring-kube-state-metrics-xxxxx-xxxxx                   1/1     Running   60s
monitoring-prometheus-node-exporter-xxxxx                   1/1     Running   60s
prometheus-monitoring-kube-prometheus-prometheus-0           2/2     Running   60s
```

**Access Grafana:** Open http://localhost:30090 in your browser

**Login credentials:**
- Username: `admin`
- Password: `admin123`

**🎉 You should see the Grafana home page!**

---

## 5.3 — Deploy PostgreSQL Exporter

> The Prometheus stack monitors Kubernetes itself, but it doesn't know about PostgreSQL metrics (connections, transactions, cache hit ratio). The **PostgreSQL Exporter** connects to your PostgreSQL database and exposes these metrics for Prometheus to scrape.

**📄 File: `kubernetes/postgres-exporter.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# PostgreSQL Exporter
#
# This container connects to your PostgreSQL database and translates
# its internal metrics into Prometheus format.
#
# Metrics it exposes:
# - pg_stat_activity (active connections, query states)
# - pg_stat_database (transactions, cache hit ratio)
# - pg_stat_user_tables (table sizes, dead tuples)
# - pg_settings (PostgreSQL configuration)
# - And many more...
#
# Think of it as an OEM agent for PostgreSQL → Prometheus.
# ═══════════════════════════════════════════════════════════════════
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres-exporter
  labels:
    app: postgres-exporter
spec:
  replicas: 1
  selector:
    matchLabels:
      app: postgres-exporter
  template:
    metadata:
      labels:
        app: postgres-exporter
      annotations:
        # These annotations tell Prometheus to automatically scrape this pod
        prometheus.io/scrape: "true"
        prometheus.io/port: "9187"
        prometheus.io/path: "/metrics"
    spec:
      containers:
        - name: postgres-exporter
          image: prometheuscommunity/postgres-exporter:v0.15.0
          ports:
            - containerPort: 9187
              name: metrics
          env:
            - name: DATA_SOURCE_URI
              value: "platform-postgres:5432/platform?sslmode=disable"
            - name: DATA_SOURCE_USER
              valueFrom:
                secretKeyRef:
                  name: devops-platform-db-secret
                  key: POSTGRES_USER
            - name: DATA_SOURCE_PASS
              valueFrom:
                secretKeyRef:
                  name: devops-platform-db-secret
                  key: POSTGRES_PASSWORD
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              cpu: 100m
              memory: 128Mi
---
# Service for the exporter so Prometheus can find it
apiVersion: v1
kind: Service
metadata:
  name: postgres-exporter
  labels:
    app: postgres-exporter
spec:
  ports:
    - port: 9187
      targetPort: 9187
      name: metrics
  selector:
    app: postgres-exporter
```

**Deploy it:**
```powershell
kubectl apply -f kubernetes/postgres-exporter.yaml
```

**Verify:**
```powershell
kubectl get pods -l app=postgres-exporter
```

**Expected output:**
```
NAME                                 READY   STATUS    AGE
postgres-exporter-xxxxx-xxxxx        1/1     Running   30s
```

---

## 5.4 — Configure Prometheus to Scrape Our App and PostgreSQL Exporter

We need to tell Prometheus about our additional scrape targets. Create a ServiceMonitor (a custom resource that the Prometheus Operator understands):

**📄 File: `kubernetes/service-monitors.yaml`**
```yaml
# ServiceMonitor for our FastAPI application
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: devops-platform-monitor
  namespace: monitoring
  labels:
    release: monitoring    # Must match the Prometheus stack's label selector
spec:
  namespaceSelector:
    matchNames:
      - default
  selector:
    matchLabels:
      app.kubernetes.io/name: devops-platform
  endpoints:
    - port: http
      path: /metrics
      interval: 15s
---
# ServiceMonitor for PostgreSQL Exporter
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: postgres-exporter-monitor
  namespace: monitoring
  labels:
    release: monitoring
spec:
  namespaceSelector:
    matchNames:
      - default
  selector:
    matchLabels:
      app: postgres-exporter
  endpoints:
    - port: metrics
      path: /metrics
      interval: 15s
```

```powershell
kubectl apply -f kubernetes/service-monitors.yaml
```

> [!TIP]
> **Verifying Prometheus scraping:** Port-forward to the Prometheus UI:
> ```powershell
> kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090
> ```
> Then open http://localhost:9090/targets — both `devops-platform-monitor` and `postgres-exporter-monitor` targets should show "UP". Note that `kube-prometheus-stack` ignores `prometheus.io/scrape` pod annotations by default; it discovers targets via `ServiceMonitor` / `PodMonitor` resources (which require the `release: monitoring` label and matching Service port names like `http` and `metrics`).

---

## 5.5 — Create Grafana Dashboards

Now let's create dashboards in Grafana to visualize everything.

1. **Open Grafana:** http://localhost:30090 (login: admin / admin123)

2. **Click** the `+` icon in the left sidebar → **"New dashboard"**

3. **Click** "Add visualization"

4. **Select** "Prometheus" as the data source

### Dashboard 1: Application Metrics

Create these panels one by one (click "Add panel" for each):

**Panel 1 — Request Rate (requests/second):**
- Title: `Request Rate`
- Query: `rate(http_requests_total[5m])`
- Visualization: Time series

**Panel 2 — Request Latency P95:**
- Title: `P95 Latency`
- Query: `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))`
- Visualization: Time series
- Unit: seconds

**Panel 3 — Active DB Connections:**
- Title: `Active DB Connections`
- Query: `db_connections_active`
- Visualization: Gauge
- Max: 20

**Panel 4 — Error Rate:**
- Title: `Error Rate`
- Query: `rate(http_requests_total{status=~"5.."}[5m])`
- Visualization: Time series

**Panel 5 — Total Servers Registered:**
- Title: `Servers in Inventory`
- Query: `app_servers_registered_total`
- Visualization: Stat

5. **Save the dashboard** → Name it "DevOps Platform - Application"

### Dashboard 2: PostgreSQL Metrics

Create a new dashboard with these panels:

**Panel 1 — Active Connections:**
- Query: `pg_stat_activity_count`
- Visualization: Gauge

**Panel 2 — Transactions per Second:**
- Query: `rate(pg_stat_database_xact_commit{datname="platform"}[5m])`
- Visualization: Time series

**Panel 3 — Cache Hit Ratio:**
- Query: `pg_stat_database_blks_hit{datname="platform"} / (pg_stat_database_blks_hit{datname="platform"} + pg_stat_database_blks_read{datname="platform"})`
- Visualization: Gauge (0 to 1, display as percent)

**Panel 4 — Database Size:**
- Query: `pg_database_size_bytes{datname="platform"}`
- Visualization: Stat
- Unit: bytes(SI)

6. **Save** → Name it "DevOps Platform - PostgreSQL"

> [!TIP]
> **Shortcut: Import pre-built dashboards.**
> Instead of building from scratch, you can import community dashboards:
> - Go to Grafana → Dashboards → Import
> - Dashboard ID `9628` → PostgreSQL metrics dashboard
> - Dashboard ID `1860` → Node Exporter (system metrics)
> - Data source: select "Prometheus"

> [!TIP]
> **Persist your dashboards:** Dashboards created manually in the Grafana UI are lost if the Grafana pod restarts. Once you're happy with them, export each dashboard (Share → Export → Save to file) into `monitoring/` so you can re-import them or provision them via ConfigMap later.

---

## 5.6 — Generate Some Data for the Dashboards

Let's create multiple servers so our dashboards have something to show:

```powershell
# Create a bunch of test servers
$servers = @(
    '{"hostname":"db-prod-pg-01","engine":"postgresql","engine_version":"16.4","environment":"production","region":"ap-south-1","cpu_cores":8,"memory_gb":32,"storage_gb":500}',
    '{"hostname":"db-prod-pg-02","engine":"postgresql","engine_version":"16.4","environment":"production","region":"ap-south-1","cpu_cores":8,"memory_gb":32,"storage_gb":500}',
    '{"hostname":"db-stg-pg-01","engine":"postgresql","engine_version":"16.4","environment":"staging","region":"ap-south-1","cpu_cores":4,"memory_gb":16,"storage_gb":200}',
    '{"hostname":"db-prod-oracle-01","engine":"oracle","engine_version":"19c","environment":"production","region":"us-east-1","cpu_cores":16,"memory_gb":64,"storage_gb":1000}',
    '{"hostname":"aurora-prod-01","engine":"aurora-postgresql","engine_version":"15.4","environment":"production","region":"ap-south-1","cpu_cores":16,"memory_gb":64,"storage_gb":1000}',
    '{"hostname":"db-dev-pg-01","engine":"postgresql","engine_version":"16.4","environment":"development","region":"ap-south-1","cpu_cores":2,"memory_gb":8,"storage_gb":100}',
    '{"hostname":"db-dr-pg-01","engine":"postgresql","engine_version":"16.4","environment":"dr","region":"us-west-2","cpu_cores":8,"memory_gb":32,"storage_gb":500}'
)

foreach ($s in $servers) {
    Invoke-RestMethod -Method Post -Uri http://localhost:30080/api/v1/servers -ContentType "application/json" -Body $s
    Start-Sleep -Milliseconds 500
}
```

Now check your Grafana dashboards — you should see the metrics updating!

---

## ✅ Phase 5 Checkpoint

- ✅ Prometheus running and scraping your app + PostgreSQL
- ✅ Grafana accessible at http://localhost:30090
- ✅ Application dashboard with request rate, latency, connections
- ✅ PostgreSQL dashboard with connections, transactions, cache hit ratio
- ✅ Test data created

**Commit:**
```powershell
git add -A
git commit -m "feat: add Prometheus and Grafana monitoring with PostgreSQL exporter"
git push origin main
```

---
---

# Phase 6: CI/CD with GitHub Actions (Sunday, 11:30 - 13:30)

> **🎯 Goal:** Create an automated pipeline that runs tests and builds Docker images on every code push.

---

## 6.1 — What is CI/CD?

> **CI (Continuous Integration):** Every time you push code to GitHub, automated checks run:
> - Lint the code (check for style issues)
> - Run unit tests
> - Build the Docker image
> If any check fails, the team is notified immediately.
>
> **CD (Continuous Delivery/Deployment):** After CI passes, the new Docker image is automatically pushed to a container registry and (optionally) deployed to production.
>
> **GitHub Actions** is GitHub's built-in CI/CD system. You define workflows in YAML files under `.github/workflows/`. GitHub runs them automatically on events (push, pull request, schedule).
>
> **Think of it as:** A robot that automatically tests and packages your code every time you push.

---

## 6.2 — Create the Pipeline

**📄 File: `.github/workflows/ci-cd.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# CI/CD PIPELINE
#
# This runs automatically when you push code to GitHub.
#
# Pipeline stages:
# 1. LINT — Check code style (flake8)
# 2. TEST — Run unit tests with a real PostgreSQL database
# 3. BUILD — Build Docker image and push to GitHub Container Registry
#
# The pipeline runs on GitHub's free servers — no cost for public repos.
# ═══════════════════════════════════════════════════════════════════

name: CI/CD Pipeline

# When should this pipeline run?
on:
  push:
    branches: [main]        # Run on every push to main
  pull_request:
    branches: [main]        # Run on every PR targeting main

# Environment variables shared across all jobs
env:
  REGISTRY: ghcr.io                           # GitHub Container Registry
  IMAGE_NAME: ${{ github.repository }}         # your-username/database-platform

jobs:
  # ─────────────────────────────────────────────────────
  # JOB 1: LINT — Code Quality Checks
  # ─────────────────────────────────────────────────────
  lint:
    name: "🔍 Code Quality"
    runs-on: ubuntu-latest       # Run on a free Ubuntu server provided by GitHub

    steps:
      # Step 1: Check out the code from the repository
      - name: Checkout code
        uses: actions/checkout@v4

      # Step 2: Set up Python
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      # Step 3: Install linting tools
      - name: Install linters
        run: pip install flake8

      # Step 4: Run flake8 (checks for syntax errors and style issues)
      - name: Run flake8
        run: flake8 app/ --max-line-length=120 --ignore=E501,W503

  # ─────────────────────────────────────────────────────
  # JOB 2: TEST — Unit Tests with Real PostgreSQL
  # ─────────────────────────────────────────────────────
  test:
    name: "🧪 Unit Tests"
    runs-on: ubuntu-latest
    needs: lint                  # Only run if linting passes

    # GitHub Actions can spin up service containers!
    # This starts a real PostgreSQL database for our tests.
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: test_db
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: |
          pip install -r app/requirements.txt
          pip install pytest pytest-cov

      - name: Run tests
        env:
          DATABASE_URL: postgresql://test:test@localhost:5432/test_db
        run: |
          cd app && python -c "from database import Base, engine; Base.metadata.create_all(bind=engine)"
          cd .. && pytest tests/ -v --tb=short

  # ─────────────────────────────────────────────────────
  # JOB 3: BUILD — Build and Push Docker Image
  # ─────────────────────────────────────────────────────
  build-and-push:
    name: "🐳 Build & Push Image"
    runs-on: ubuntu-latest
    needs: test                  # Only run if tests pass
    # Only build on push to main (not on PRs)
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'

    permissions:
      contents: read
      packages: write            # Needed to push to GitHub Container Registry

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      # Log into GitHub Container Registry
      - name: Log in to GHCR
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}    # Auto-provided by GitHub

      # Build and push the Docker image
      - name: Build and push Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
```

---

## 6.3 — Push and Watch the Pipeline Run

```powershell
git add -A
git commit -m "ci: add GitHub Actions CI/CD pipeline"
git push origin main
```

Now go to your GitHub repository in the browser:
1. Click the **"Actions"** tab
2. You should see your workflow running!
3. Click on it to watch the progress

**Expected:** You'll see three jobs: Lint → Test → Build, each with green checkmarks.

> [!TIP]
> - If the test job fails, check the error logs in the Actions tab. The schema validation tests should pass regardless. If you later expand `tests/test_health.py` to use FastAPI's `TestClient`, add `httpx` to the `pip install` step.
> - Packages pushed to `ghcr.io` default to **private** visibility until you make them public in GitHub (Packages → Package settings → Change visibility). Also note that Phase 4/7 still uses the local `devops-platform:v1` image loaded into Kind — to deploy CI-built images instead, update `app.image.repository` and `app.image.tag` in `helm/devops-platform/values.yaml` to point to `ghcr.io/YOUR_GITHUB_USERNAME/database-platform`.

---

## ✅ Phase 6 Checkpoint

- ✅ GitHub Actions workflow created
- ✅ Pipeline runs on every push
- ✅ Lint → Test → Build stages working
- ✅ Docker image pushed to GitHub Container Registry (ghcr.io)

---
---

# Phase 7: GitOps with ArgoCD (Sunday, 14:00 - 15:30)

> **🎯 Goal:** Install ArgoCD and configure it to automatically deploy changes from your Git repo to Kubernetes.

---

## 7.1 — What is GitOps?

> **Normal deployment:** Developer builds image → SSH into server → run `kubectl apply` → hope it works
>
> **GitOps deployment:** Developer pushes to Git → ArgoCD notices the change → ArgoCD automatically updates Kubernetes → guaranteed to match Git
>
> **The core idea:** Git is the single source of truth. Whatever is in Git IS what's running in your cluster. If someone manually changes something in the cluster, ArgoCD reverts it back to match Git.
>
> **ArgoCD** is the most popular GitOps tool for Kubernetes.

---

## 7.2 — Install ArgoCD

```powershell
# Create ArgoCD namespace
kubectl create namespace argocd

# Install ArgoCD
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

**Wait for all ArgoCD pods to be ready (takes 1-2 minutes):**
```powershell
kubectl get pods -n argocd -w
```

**Expected (wait until all show Running):**
```
NAME                                               READY   STATUS    AGE
argocd-application-controller-0                    1/1     Running   60s
argocd-applicationset-controller-xxxxx             1/1     Running   60s
argocd-dex-server-xxxxx                            1/1     Running   60s
argocd-notifications-controller-xxxxx              1/1     Running   60s
argocd-redis-xxxxx                                 1/1     Running   60s
argocd-repo-server-xxxxx                           1/1     Running   60s
argocd-server-xxxxx                                1/1     Running   60s
```

**Expose ArgoCD UI:**
```powershell
# Patch the ArgoCD server to use NodePort
kubectl patch svc argocd-server -n argocd --type=json -p '[{"op":"replace","path":"/spec/type","value":"NodePort"},{"op":"replace","path":"/spec/ports/0/nodePort","value":30100}]'
```

**Get the admin password:**
```powershell
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | ForEach-Object { [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($_)) }
```

**Copy the output** — that's your ArgoCD password.

**Access ArgoCD UI:** Open https://localhost:30100 in your browser.

> [!WARNING]
> Your browser will warn about an insecure certificate. Click "Advanced" → "Proceed to localhost" (this is safe — it's your local machine).

**Login:**
- Username: `admin`
- Password: (the password you copied above)

---

## 7.3 — Create the ArgoCD Application

**📄 File: `argocd/application.yaml`**
```yaml
# ═══════════════════════════════════════════════════════════════════
# ARGOCD APPLICATION
#
# This tells ArgoCD:
# "Watch this Git repo. Whenever the Helm chart changes,
#  automatically update the Kubernetes cluster to match."
#
# syncPolicy.automated means:
# - prune: true    → Delete resources that are no longer in Git
# - selfHeal: true → If someone manually changes something in K8s,
#                     revert it back to match Git
# ═══════════════════════════════════════════════════════════════════
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: devops-platform
  namespace: argocd
spec:
  project: default

  source:
    # Point to YOUR GitHub repo (change this!)
    repoURL: https://github.com/YOUR_GITHUB_USERNAME/database-platform.git
    targetRevision: main           # Watch the main branch
    path: helm/devops-platform     # Path to the Helm chart in the repo
    helm:
      releaseName: platform

  destination:
    server: https://kubernetes.default.svc    # Deploy to this cluster
    namespace: default

  # Ignore replica count diffs so selfHeal doesn't fight the HPA
  ignoreDifferences:
    - group: apps
      kind: Deployment
      jsonPointers:
        - /spec/replicas

  syncPolicy:
    automated:
      prune: true         # Remove K8s resources not in Git
      selfHeal: true      # Fix manual changes automatically
    syncOptions:
      - CreateNamespace=true
```

> [!IMPORTANT]
> - **Replace `YOUR_GITHUB_USERNAME` in the `repoURL` field** with your actual GitHub username before applying.
> - **Uninstall the manual Phase 4 Helm release first** so ArgoCD owns the resources cleanly without conflicts:
>   ```powershell
>   helm uninstall platform
>   ```

**Apply it:**
```powershell
kubectl apply -f argocd/application.yaml
```

**Check ArgoCD UI:** Go to https://localhost:30100 — you should see your app with a status of "Synced" and "Healthy" (this may take a minute).

---

## 7.4 — Test GitOps in Action

Let's prove that ArgoCD auto-deploys changes:

1. **Edit** `helm/devops-platform/values.yaml` — change `autoscaling.minReplicas: 2` to `minReplicas: 3` (this works cleanly while HPA is enabled)

2. **Commit and push:**
   ```powershell
   git add -A
   git commit -m "scale: increase minReplicas to 3"
   git push origin main
   ```

3. **Watch ArgoCD UI** — within 3 minutes (ArgoCD polls every 3 min by default), you should see it detect the change and sync

4. **Verify:**
   ```powershell
   kubectl get pods
   ```
   You should now see **3** app pods instead of 2.

**Change `minReplicas` back to `2`, commit and push again.**

---

## ✅ Phase 7 Checkpoint

- ✅ ArgoCD installed and running
- ✅ ArgoCD UI accessible at https://localhost:30100
- ✅ App shows as "Synced" and "Healthy"
- ✅ Tested auto-sync by changing replicas

**Commit:**
```powershell
git add -A
git commit -m "feat: add ArgoCD GitOps configuration"
git push origin main
```

---
---

# Phase 8: Load Testing & Auto-Scaling Demo (Sunday, 15:30 - 16:30)

> **🎯 Goal:** Generate real traffic to your app, watch the HPA auto-scale, and capture screenshots for your README.

---

## 8.1 — What is Load Testing?

> Load testing simulates many users hitting your app simultaneously. This lets you:
> 1. Verify the app doesn't crash under load
> 2. See the HPA (auto-scaler) add more pods
> 3. Watch Grafana dashboards light up with real metrics
> 4. Take impressive screenshots for your portfolio

---

## 8.2 — Install and Run Locust

```powershell
pip install locust
```

**📄 File: `loadtest/locustfile.py`**
```python
"""
Load test for the DevOps Database Platform.

Locust simulates multiple users hitting the API simultaneously.
Each "user" repeatedly calls the endpoints below, with random waits.

Run with: locust -f loadtest/locustfile.py --host=http://localhost:30080
Then open: http://localhost:8089
"""
from locust import HttpUser, task, between
import random


class PlatformUser(HttpUser):
    """Simulates a user interacting with our API."""

    # Each user waits 0.5-2 seconds between requests
    wait_time = between(0.5, 2)

    @task(5)  # Weight 5 — this runs most often
    def list_servers(self):
        """List all servers — the most common operation."""
        self.client.get("/api/v1/servers")

    @task(3)  # Weight 3
    def health_check(self):
        """Check app health."""
        self.client.get("/healthz")

    @task(2)  # Weight 2
    def get_stats(self):
        """Get inventory statistics."""
        self.client.get("/api/v1/stats")

    @task(1)  # Weight 1 — least frequent
    def create_server(self):
        """Create a new server (simulates onboarding)."""
        regions = ["ap-south-1", "us-east-1", "eu-west-1", "us-west-2"]
        engines = ["postgresql", "oracle", "aurora-postgresql", "mysql"]
        envs = ["production", "staging", "development"]

        self.client.post("/api/v1/servers", json={
            "hostname": f"load-test-db-{random.randint(10000, 99999)}",
            "engine": random.choice(engines),
            "engine_version": "16.4",
            "environment": random.choice(envs),
            "region": random.choice(regions),
            "cpu_cores": random.choice([4, 8, 16, 32]),
            "memory_gb": random.choice([16, 32, 64, 128]),
            "storage_gb": random.choice([100, 500, 1000, 2000]),
        })

    @task(1)
    def get_metrics(self):
        """Hit the metrics endpoint."""
        self.client.get("/metrics")
```

**Run the load test:**
```powershell
cd C:\Users\USER\Documents\Projects\database-platform
locust -f loadtest/locustfile.py --host=http://localhost:30080
```

**Open the Locust UI:** http://localhost:8089

**Settings:**
- Number of users: `50` (start with 50, increase to 100+ later)
- Ramp up: `10` users/second
- Click **"Start"**

---

## 8.3 — What to Watch During the Load Test

Open these windows side by side:

**Window 1 — Locust UI** (http://localhost:8089):
- Watch the request rate and response times

**Window 2 — Grafana** (http://localhost:30090):
- Open your Application dashboard
- Watch request rate spike and latency increase

**Window 3 — Terminal (kubectl):**
```powershell
# Watch HPA scaling in real-time
kubectl get hpa -w
```

**Expected:** As CPU usage increases, you'll see:
```
NAME                     REFERENCE                    TARGETS    MINPODS   MAXPODS   REPLICAS
devops-platform-hpa      Deployment/devops-platform   85%/70%    2         10        2
devops-platform-hpa      Deployment/devops-platform   92%/70%    2         10        4   ← Scaling!
devops-platform-hpa      Deployment/devops-platform   65%/70%    2         10        5
```

> [!NOTE]
> HPA requires `metrics-server` (installed in Phase 4.3) and may take a few minutes to react. If `TARGETS` shows `<unknown>/70%`, verify `kubectl get pods -n kube-system -l k8s-app=metrics-server` is running. If CPU stays below 70%, increase the Locust user count to 100 or 200.

---

## 8.4 — Take Screenshots! 📸

**Take screenshots of all of these** for your README:
1. **Locust dashboard** — showing request rate and response times
2. **Grafana Application dashboard** — showing request rate, latency, DB connections
3. **Grafana PostgreSQL dashboard** — showing transactions, cache hit ratio
4. **kubectl get hpa** — showing replicas scaling up
5. **ArgoCD UI** — showing app as "Synced" and "Healthy"
6. **GitHub Actions** — showing green pipeline

Save them in a `docs/screenshots/` folder:
```powershell
mkdir docs
mkdir docs\screenshots
# Save your screenshots here
```

---

## ✅ Phase 8 Checkpoint

- ✅ Load test running with Locust
- ✅ Grafana dashboards showing real metrics
- ✅ HPA scaling observed (or attempted)
- ✅ Screenshots taken

**Stop the load test** (press Ctrl+C in the Locust terminal or click Stop in the UI).

**Commit:**
```powershell
git add -A
git commit -m "feat: add Locust load testing"
git push origin main
```

---
---

# Phase 9: Polish & README (Sunday, 16:30 - 18:00)

> **🎯 Goal:** Write a killer README and add a Makefile for easy commands. This is what recruiters see.

---

## 9.1 — Create a Makefile

> A Makefile lets you run complex commands with simple shortcuts like `make deploy`. Recruiters love seeing this — it shows you care about developer experience.
>
> **On Windows:** `make` isn't installed by default, and this Makefile uses bash syntax (`grep`, `|| true`, `$$`). Run it from **Git Bash** or **WSL** (after installing `make`, e.g., `choco install make` or `sudo apt install make`).

**📄 File: `Makefile`**
```makefile
.PHONY: help setup cluster build deploy monitor test load-test clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Install prerequisites and create Kind cluster
	kind create cluster --config kind-cluster.yaml --name devops-lab

build: ## Build Docker image and load into Kind
	docker build -t devops-platform:v1 .
	kind load docker-image devops-platform:v1 --name devops-lab

deploy: ## Deploy application with Helm
	helm install platform helm/devops-platform || helm upgrade platform helm/devops-platform

monitor: ## Install Prometheus + Grafana monitoring stack
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts || true
	helm repo update
	helm install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace --set grafana.service.type=NodePort --set grafana.service.nodePort=30090 --set grafana.adminPassword=admin123 || true
	kubectl apply -f kubernetes/postgres-exporter.yaml
	kubectl apply -f kubernetes/service-monitors.yaml

gitops: ## Install ArgoCD and configure GitOps
	kubectl create namespace argocd || true
	kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

test: ## Run unit tests
	pytest tests/ -v

load-test: ## Run load tests with Locust
	locust -f loadtest/locustfile.py --host=http://localhost:30080

status: ## Show cluster status
	@echo "=== Nodes ==="
	kubectl get nodes
	@echo ""
	@echo "=== Pods ==="
	kubectl get pods --all-namespaces
	@echo ""
	@echo "=== Services ==="
	kubectl get svc
	@echo ""
	@echo "=== HPA ==="
	kubectl get hpa

clean: ## Destroy the Kind cluster and clean up
	kind delete cluster --name devops-lab
	docker compose down -v || true
```

---

## 9.2 — Write the README

Replace the auto-generated README with a polished version. Include:

1. **Project title + one-line description**
2. **Architecture diagram** (create one using [draw.io](https://app.diagrams.net/) or [Excalidraw](https://excalidraw.com/) and save as PNG in `docs/`)
3. **Tech stack table** with version numbers
4. **Screenshots** (embedded from `docs/screenshots/`)
5. **Quick start commands** (`make setup && make build && make deploy`)
6. **What I learned** section

> [!IMPORTANT]
> The README is the first (and possibly only) thing a recruiter sees. An architecture diagram + screenshots should tell the entire story at a glance.

---

## ✅ Phase 9 Checkpoint

- ✅ Makefile with helpful commands
- ✅ Polished README with architecture diagram
- ✅ Screenshots embedded
- ✅ Everything committed and pushed

**Final commit:**
```powershell
git add -A
git commit -m "docs: add README, Makefile, and architecture diagram"
git push origin main
```

**🏆 YOU'RE DONE! Congratulations!**

---
---

# Troubleshooting Guide

## Docker Issues

| Problem | Solution |
|---|---|
| `docker: command not found` | Restart PowerShell. If still failing, reinstall Docker Desktop. |
| `docker compose up` fails with port conflict | Another service is using the port. Run `netstat -ano \| findstr :5432` to find it, then kill the process. |
| `Cannot connect to the Docker daemon` | Open Docker Desktop and make sure it's running (check system tray). |
| Image build fails at `pip install` | Check your `requirements.txt` for typos. Make sure each package is on its own line. |
| `no matching manifest for windows/amd64` | In Docker Desktop → Settings → General → Enable "Use the WSL 2 based engine". |

## Kubernetes / Kind Issues

| Problem | Solution |
|---|---|
| `kind create cluster` hangs or fails | Increase Docker Desktop memory to 8GB (Settings → Resources). |
| Pods stuck in `Pending` | Run `kubectl describe pod <name>` — likely insufficient resources. |
| Pods in `CrashLoopBackOff` | Run `kubectl logs <pod-name>` to see the error. Usually a config issue. |
| Pods in `ImagePullBackOff` | The image isn't in Kind. Run `kind load docker-image devops-platform:v1 --name devops-lab` again. |
| `kubectl` commands return `connection refused` | Run `kubectl config use-context kind-devops-lab` to switch to the right cluster. |
| Can't access http://localhost:30080 | Check `kubectl get svc` — the NodePort might be different. Also verify Kind's extraPortMappings. |

## Terraform Issues

| Problem | Solution |
|---|---|
| `terraform init` fails | Check internet connection. The Docker provider needs to be downloaded. |
| `terraform apply` fails with Docker error | Make sure Docker Desktop is running. |
| Port conflict on apply | Change `db_port` in `terraform.tfvars` to a different port. |

## Helm Issues

| Problem | Solution |
|---|---|
| `helm install` fails with "already exists" | Run `helm uninstall platform` first, then try again. |
| Template rendering errors | Run `helm template platform helm/devops-platform` to see the rendered YAML and find syntax errors. |
| Values not being applied | Check indentation in `values.yaml` — YAML is very sensitive to spaces. |

## General Tips

```powershell
# Nuclear option — destroy everything and start fresh:
kind delete cluster --name devops-lab
docker system prune -a --volumes    # WARNING: deletes ALL Docker data
# Then start from Phase 4.3 (kind create cluster)

# Check what's using a port:
netstat -ano | findstr :8000

# Check Docker resource usage:
docker stats

# Check Kind cluster health:
kubectl cluster-info
kubectl get componentstatuses
```