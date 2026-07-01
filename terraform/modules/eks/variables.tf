variable "cluster_name"         { type = string }
variable "kubernetes_version"    { type = string; default = "1.30" }
variable "environment"           { type = string }
variable "public_subnet_ids"     { type = list(string) }
variable "private_subnet_ids"    { type = list(string) }
variable "public_access_cidrs"   { type = list(string); default = ["0.0.0.0/0"] }
variable "node_instance_types"   { type = list(string); default = ["t3.medium"] }
variable "node_desired_size"     { type = number; default = 3 }
variable "node_min_size"         { type = number; default = 2 }
variable "node_max_size"         { type = number; default = 20 }
variable "admin_iam_arns"        { type = list(string); default = [] }
variable "tags"                  { type = map(string); default = {} }
