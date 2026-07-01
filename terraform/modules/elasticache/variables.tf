variable "cluster_id"           { type = string }
variable "vpc_id"               { type = string }
variable "subnet_ids"           { type = list(string) }
variable "allowed_cidr_blocks"  { type = list(string) }
variable "node_type"            { type = string; default = "cache.t3.medium" }
variable "num_cache_clusters"   { type = number; default = 2 }
variable "multi_az"             { type = bool; default = true }
variable "tags"                 { type = map(string); default = {} }
