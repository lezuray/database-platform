# ═══════════════════════════════════════════════════════════════════
# VARIABLE VALUES — these override the defaults in variables.tf
#
# In a real project, you'd have:
#   terraform.tfvars       → shared defaults
#   dev.tfvars             → dev-specific values
#   staging.tfvars         → staging-specific values  
#   prod.tfvars            → production values
#
# Then run: terraform apply -var-file="prod.tfvars"
# ═══════════════════════════════════════════════════════════════════

environment      = "dev"
db_user          = "devops"
db_password      = "devops123"
db_name          = "platform"
db_port          = 5433
postgres_version = "16"