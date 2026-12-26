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
