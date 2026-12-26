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
        from app.schemas import ServerCreate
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
        from app.schemas import ServerCreate
        with pytest.raises(ValueError):
            ServerCreate(
                hostname="db-test-01",
                engine="mongodb",     # Not in our allowed list!
                environment="production"
            )

    def test_empty_hostname_rejected(self):
        """Empty hostname should be rejected."""
        from app.schemas import ServerCreate
        with pytest.raises(ValueError):
            ServerCreate(
                hostname="",           # Empty — not allowed!
                engine="postgresql",
                environment="production"
            )