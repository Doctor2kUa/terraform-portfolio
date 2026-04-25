




provider "aws" {
  region = var.region
}

variable "region" {
  type        = string
  description = "AWS region to deploy"
  default     = "eu-central-1"
}

variable "release_version" {
  type        = string
  description = "Used for naming resources"
  default     = "core-1-1"
}

variable "otel_layer_arn" {
  type        = string
  description = "ARN of the AWS OpenTelemetry Distro Python Lambda layer to attach (leave empty to disable)"
  default     = "arn:aws:lambda:eu-central-1:901920570463:layer:aws-otel-python-amd64-ver-1-32-0:2"
}

# Each function -> runtime + handler (zip will be hardcoded below)
variable "function_list" {
  description = "Map of functions to build. Key becomes path/queue/lambda name."
  type = map(object({
    lambda_handler        = string
    lambda_runtime        = string
    lambda_zip_path       = string
    lambda_layer_zip_path = optional(string)
  }))
}
