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
    ip_address = Column(String(45), nullable=True)           # IPv4 or IPv6
    engine = Column(String(50), nullable=False)              # postgresql, oracle, mysql
    engine_version = Column(String(20), nullable=True)       # e.g., "16.4", "19c"
    environment = Column(String(20), nullable=False)         # production, staging, dev
    region = Column(String(50), nullable=True)               # e.g., "ap-south-1", "us-east-1"
    status = Column(String(20), default="active")            # active, maintenance, decommissioned
    cpu_cores = Column(Integer, nullable=True)
    memory_gb = Column(Float, nullable=True)
    storage_gb = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())