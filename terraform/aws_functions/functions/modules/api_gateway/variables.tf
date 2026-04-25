variable "log_group_arn" {
  description = "CloudWatch Logs group ARN for access logs"
  type        = string
  default     = null
}

variable "region" {
  description = "AWS region"
  type        = string
}

variable "release_version" {
  description = "Name/version used for API naming"
  type        = string
}

variable "stage_name" {
  description = "API Gateway stage name"
  type        = string
}

variable "paths" {
  description = "Set of function/path names (must match Lambda function names)"
  type        = set(string)
}

variable "lambda_arn_map" {
  description = "Map of path => Lambda function ARN"
  type        = map(string)
}