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