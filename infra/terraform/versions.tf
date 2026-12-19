terraform {
  required_version = "= 1.17.3"
  backend "s3" {}
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.75.0"
    }
  }
}
provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = "AegisForge", ManagedBy = "Terraform", Environment = "production" }
  }
}
