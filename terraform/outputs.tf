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