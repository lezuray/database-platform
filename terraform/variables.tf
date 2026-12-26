# ═══════════════════════════════════════════════════════════════════
# VARIABLES — these are like parameters in a CloudFormation template.
# You define them here and provide values in terraform.tfvars
#
# This lets you use the SAME Terraform code for dev, staging, prod
# by just changing the variable values.
# ═══════════════════════════════════════════════════════════════════

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "db_user" {
  description = "PostgreSQL database username"
  type        = string
  default     = "devops"
}

variable "db_password" {
  description = "PostgreSQL database password"
  type        = string
  sensitive   = true     # Terraform won't show this value in output
  default     = "devops123"
}

variable "db_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "platform"
}

variable "db_port" {
  description = "External port for PostgreSQL"
  type        = number
  default     = 5433     # Using 5433 to avoid conflict with Docker Compose's 5432
}

variable "postgres_version" {
  description = "PostgreSQL Docker image version"
  type        = string
  default     = "16"
}