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