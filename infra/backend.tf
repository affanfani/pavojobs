#--------------------------------------------------------------------------------
# This file is used to configure the backend for the Terraform state file.
#--------------------------------------------------------------------------------
terraform {
  required_version = ">= 1.0.0"

  backend "s3" {
  }
}
