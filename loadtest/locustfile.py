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