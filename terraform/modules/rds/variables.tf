variable "identifier"           { type = string }
variable "vpc_id"               { type = string }
variable "subnet_ids"           { type = list(string) }
variable "allowed_cidr_blocks"  { type = list(string) }
variable "instance_class"       { type = string; default = "db.t3.medium" }
variable "allocated_storage"    { type = number; default = 20 }
variable "max_allocated_storage"{ type = number; default = 100 }
variable "db_name"              { type = string; default = "gameops" }
variable "db_username"          { type = string }
variable "db_password"          { type = string; sensitive = true }
variable "multi_az"             { type = bool; default = true }
variable "deletion_protection"  { type = bool; default = true }
variable "tags"                 { type = map(string); default = {} }
