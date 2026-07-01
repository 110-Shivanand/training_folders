###############################################################################
# Production Environment — Game Ops System on AWS EKS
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
    bucket         = "gameops-terraform-state-prod"
    key            = "prod/terraform.tfstate"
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
    Environment = "prod"
    ManagedBy   = "terraform"
    Team        = "platform"
  }
  name = "gameops-prod"
}

# ── VPC ───────────────────────────────────────────────────────────────────────
module "vpc" {
  source = "../../modules/vpc"

  name         = local.name
  cluster_name = local.name
  vpc_cidr     = "10.0.0.0/16"

  availability_zones   = ["us-east-1a", "us-east-1b", "us-east-1c"]
  public_subnet_cidrs  = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  private_subnet_cidrs = ["10.0.11.0/24", "10.0.12.0/24", "10.0.13.0/24"]

  tags = local.common_tags
}

# ── EKS Cluster ───────────────────────────────────────────────────────────────
module "eks" {
  source = "../../modules/eks"

  cluster_name       = local.name
  environment        = "prod"
  kubernetes_version = "1.30"

  public_subnet_ids  = module.vpc.public_subnet_ids
  private_subnet_ids = module.vpc.private_subnet_ids

  node_instance_types = ["t3.large"]
  node_desired_size   = 4
  node_min_size       = 3
  node_max_size       = 20

  admin_iam_arns = var.admin_iam_arns
  tags           = local.common_tags
}

# ── RDS PostgreSQL ─────────────────────────────────────────────────────────────
module "rds" {
  source = "../../modules/rds"

  identifier  = "${local.name}-postgres"
  vpc_id      = module.vpc.vpc_id
  subnet_ids  = module.vpc.private_subnet_ids

  # Allow traffic from entire VPC CIDR
  allowed_cidr_blocks = ["10.0.0.0/16"]

  instance_class        = "db.t3.large"
  allocated_storage     = 50
  max_allocated_storage = 200

  db_name     = "gameops"
  db_username = var.db_username
  db_password = var.db_password

  multi_az           = true
  deletion_protection = true

  tags = local.common_tags
}

# ── ElastiCache Redis ─────────────────────────────────────────────────────────
module "redis" {
  source = "../../modules/elasticache"

  cluster_id          = "${local.name}-redis"
  vpc_id              = module.vpc.vpc_id
  subnet_ids          = module.vpc.private_subnet_ids
  allowed_cidr_blocks = ["10.0.0.0/16"]

  node_type          = "cache.t3.medium"
  num_cache_clusters = 2
  multi_az           = true

  tags = local.common_tags
}
