###############################################################################
# ElastiCache Module — Managed Redis for leaderboard caching
###############################################################################
resource "aws_elasticache_subnet_group" "main" {
  name       = "${var.cluster_id}-subnet-group"
  subnet_ids = var.subnet_ids
  tags       = var.tags
}

resource "aws_security_group" "redis" {
  name        = "${var.cluster_id}-redis-sg"
  description = "Allow Redis from EKS worker nodes"
  vpc_id      = var.vpc_id

  ingress {
    from_port   = 6379
    to_port     = 6379
    protocol    = "tcp"
    cidr_blocks = var.allowed_cidr_blocks
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = var.tags
}

resource "aws_elasticache_replication_group" "main" {
  replication_group_id = var.cluster_id
  description          = "Game Ops Redis leaderboard cache"

  node_type               = var.node_type
  port                    = 6379
  parameter_group_name    = "default.redis7"
  engine_version          = "7.1"
  num_cache_clusters      = var.num_cache_clusters   # 2 for HA
  multi_az_enabled        = var.multi_az
  automatic_failover_enabled = var.multi_az

  subnet_group_name       = aws_elasticache_subnet_group.main.name
  security_group_ids      = [aws_security_group.redis.id]

  at_rest_encryption_enabled = true
  transit_encryption_enabled = true

  snapshot_retention_limit = 1
  snapshot_window          = "03:30-04:30"

  tags = merge(var.tags, { Name = var.cluster_id })
}
