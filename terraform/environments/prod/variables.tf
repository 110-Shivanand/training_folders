variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "db_username" {
  type      = string
  sensitive = true
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "admin_iam_arns" {
  type    = list(string)
  default = []
  description = "List of IAM ARNs to grant EKS admin access"
}
