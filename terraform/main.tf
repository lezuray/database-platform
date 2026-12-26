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