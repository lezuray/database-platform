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
