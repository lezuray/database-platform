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