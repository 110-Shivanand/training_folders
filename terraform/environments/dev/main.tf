###############################################################################
# Dev Environment — Game Ops System (single-AZ, smaller instances)
###############################################################################
terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "gameops-terraform-state-dev"
    key            = "dev/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "gameops-terraform-locks"
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = local.common_tags
  }
}

locals {
  common_tags = {
    Project     = "game-ops-system"
    Environment = "dev"
    ManagedBy   = "terraform"
  }
  name = "gameops-dev"
}

module "vpc" {
  source = "../../modules/vpc"

  name         = local.name
  cluster_name = local.name
  vpc_cidr     = "10.1.0.0/16"

  availability_zones   = ["us-east-1a", "us-east-1b"]
  public_subnet_cidrs  = ["10.1.1.0/24", "10.1.2.0/24"]
  private_subnet_cidrs = ["10.1.11.0/24", "10.1.12.0/24"]

  tags = local.common_tags
}

module "eks" {
  source = "../../modules/eks"

  cluster_name       = local.name
  environment        = "dev"
  kubernetes_version = "1.30"

  public_subnet_ids  = module.vpc.public_subnet_ids
  private_subnet_ids = module.vpc.private_subnet_ids

  node_instance_types = ["t3.medium"]
  node_desired_size   = 2
  node_min_size       = 1
  node_max_size       = 6

  admin_iam_arns = var.admin_iam_arns
  tags           = local.common_tags
}

module "rds" {
  source = "../../modules/rds"

  identifier          = "${local.name}-postgres"
  vpc_id              = module.vpc.vpc_id
  subnet_ids          = module.vpc.private_subnet_ids
  allowed_cidr_blocks = ["10.1.0.0/16"]

  instance_class        = "db.t3.micro"
  allocated_storage     = 20
  max_allocated_storage = 50

  db_name     = "gameops"
  db_username = var.db_username
  db_password = var.db_password

  multi_az            = false
  deletion_protection = false

  tags = local.common_tags
}

module "redis" {
  source = "../../modules/elasticache"

  cluster_id          = "${local.name}-redis"
  vpc_id              = module.vpc.vpc_id
  subnet_ids          = module.vpc.private_subnet_ids
  allowed_cidr_blocks = ["10.1.0.0/16"]

  node_type          = "cache.t3.micro"
  num_cache_clusters = 1
  multi_az           = false

  tags = local.common_tags
}
